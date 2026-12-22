#!/usr/bin/env python3
"""Read a "how would you feel if you could no longer use it?" survey honestly.

Standard library only (Python 3.8+). Prints a Markdown read-out to stdout.

INPUT
-----
One row per respondent:

    respondent_id,answer,practice_type,plan,bookings_30d,main_benefit,why_text
    r0001,Very disappointed,physio,paid,42,fewer_no_shows,"Clients turn up now."
    r0002,Somewhat disappointed,dental,free,18,online_booking,

Only `answer` is required. Recognised answers (case and spacing ignored):

    Very disappointed
    Somewhat disappointed
    Not disappointed            (a bracketed note after it is allowed, as in
                                 "Not disappointed (it isn't really that useful)")
    N/A - I no longer use ...   (anything starting "N/A", or "I no longer use")

Blank answers are counted as skipped. Any other label stops the script: say
what it means with --map "label=very" (or somewhat, not, na), repeated as
needed; a label given two meanings is refused. The script never guesses which
label means what.

N/A answers are left out of the share by default (they are not judging the
product today); the sensitivity table shows the share with them counted.

WHAT IT PRINTS
--------------
The share "very disappointed" with a 95% Wilson interval; where the interval
sits against the line (default 40%, Sean Ellis's rule of thumb, not a
validated benchmark); how many responses would separate the observed share
from the line; the same by segment (simultaneous 95% intervals, minimum
--min-segment responses); by usage band; the most common coded benefits,
who-it-is-for and alternatives among the very disappointed, and separately
for any segment clearly above the line; the share with lock-in answers set
aside (those respondents stay in the count and stop counting as very
disappointed), overall and for each segment above the line, with a warning
when switching cost or sunk effort dominate their reasons; their own words;
the response rate if --asked gives how many the survey was sent to.

EXAMPLE
-------
    python survey_readout.py assets/example_responses.csv --id-col respondent_id \\
        --segment practice_type,plan --usage-col bookings_30d --min-usage 5 \\
        --benefit-col main_benefit --who-col who_for --alt-col alternative \\
        --text-col why_text
"""
import argparse
import csv
import io
import math
import re
import sys
from collections import Counter, OrderedDict
from statistics import NormalDist

VERDICTS = OrderedDict([
    ("above", "clearly above {line}"),
    ("below", "clearly below {line}"),
    ("unclear", "cannot tell from {line}"),
    ("small", "too small to read"),
])
CANON = ("very", "somewhat", "not", "na")
MIN_OVERALL = 40       # responses needed for the overall share
MIN_CODED = 10         # coded very-disappointed answers needed to rank reasons
LOCKIN_SHARE = 0.25    # lock-in share of very-disappointed reasons that triggers the warning
ND = NormalDist()


def die(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def _plain_error(self, message):
    # argparse would print a usage block; one sentence is enough.
    msg = str(message).strip()
    msg = msg[:1].upper() + msg[1:]
    if not msg.endswith("."):
        msg += "."
    die(msg + " Run with --help to see the options.")


argparse.ArgumentParser.error = _plain_error


# ------------------------------------------------------------------ reading

def read_table(path, required):
    try:
        with open(path, "rb") as fb:
            raw = fb.read()
    except FileNotFoundError:
        die(f"File not found: {path}")
    except OSError as e:
        die(f"Cannot read {path}: {e.strerror or e}")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        die(f"{path} is not UTF-8 text. Export it as a UTF-8 CSV.")
    if not text.strip():
        die(f"{path} is empty. Expected a header row with at least: {', '.join(required)}")
    reader = csv.reader(io.StringIO(text))
    header, out = None, []
    for r in reader:
        if not any(c.strip() for c in r):
            continue
        if header is None:
            header = [c.strip().lower() for c in r]
            if len(header) == 1 and (";" in header[0] or "\t" in header[0]):
                sep = "semicolons" if ";" in header[0] else "tabs"
                die(f"{path} uses {sep} between columns, not commas. Save it as a comma-separated CSV.")
            missing = [c for c in required if c not in header]
            if missing:
                die(f"{path} is missing column(s): {', '.join(missing)}. Found: {', '.join(header)}")
            if len(set(header)) != len(header):
                dup = sorted({h for h in header if header.count(h) > 1})
                die(f"{path} has the column name(s) {', '.join(dup)} more than once.")
            continue
        if len(r) != len(header):
            die(f"{path} line {reader.line_num} has {len(r)} cells; the header has {len(header)}.")
        out.append((reader.line_num, {h: c.strip() for h, c in zip(header, r)}))
    if not out:
        die(f"{path} has a header but no data rows.")
    return out


def norm_label(s):
    return re.sub(r"\s+", " ", s.strip().lower()).strip(" .!")


def classify(raw, mapping):
    s = norm_label(raw)
    if s in mapping:
        return mapping[s]
    if s == "very disappointed":
        return "very"
    if s == "somewhat disappointed":
        return "somewhat"
    if s == "not disappointed" or re.fullmatch(r"not disappointed ?\(.*\)", s):
        return "not"
    if s.startswith("n/a") or s.startswith("i no longer use"):
        return "na"
    return None


def parse_number(v, line, col):
    t = v.strip()
    if re.fullmatch(r"-?\d+,\d+", t):
        die(f"Line {line}: {col} is '{v}'. That looks like a decimal comma; write it with a point (1.5). "
            "It is not read as a thousands separator.")
    try:
        x = float(t.replace(",", ""))
    except ValueError:
        die(f"Line {line}: {col} is '{v}', expected a number.")
    if math.isnan(x) or math.isinf(x):
        die(f"Line {line}: {col} is '{v}', expected a finite number.")
    if x < 0:
        die(f"Line {line}: {col} is {v}; it cannot be negative.")
    return x


def parse_share(v, name):
    t = v.strip()
    try:
        if t.endswith("%"):
            x = float(t[:-1]) / 100
        else:
            x = float(t)
            if x > 1:
                die(f"{name} is {v}. Give it as a fraction (0.40) or with a percent sign (40%).")
    except ValueError:
        die(f"{name} is '{v}', expected a share such as 0.40 or 40%.")
    if not 0 < x < 1 or math.isnan(x):
        die(f"{name} must be between 0 and 1 (or 0% and 100%).")
    return x


# ------------------------------------------------------------------ statistics

def wilson(k, n, z):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def verdict(k, n, line, z, min_n):
    if n < min_n:
        return "small", None, None
    lo, hi = wilson(k, n, z)
    if lo > line:
        return "above", lo, hi
    if hi < line:
        return "below", lo, hi
    return "unclear", lo, hi


def needed(p, line):
    """Responses giving 80% power for a two-sided 95% test of p against the line."""
    if abs(p - line) < 0.01:
        return None
    za, zb = ND.inv_cdf(0.975), ND.inv_cdf(0.80)
    n = ((za * math.sqrt(line * (1 - line)) + zb * math.sqrt(p * (1 - p))) / abs(p - line)) ** 2
    return int(math.ceil(n))


def pct(x):
    return f"{100 * x:.1f}%"


def vword(key, line):
    return VERDICTS[key].format(line=pct(line).replace(".0%", "%"))


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser(
        description="Read a must-have ('how would you feel if you could no longer use it?') survey with intervals "
                    "and segments. Prints Markdown.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("EXAMPLE")[0])
    ap.add_argument("responses", help="CSV, one row per respondent")
    ap.add_argument("--answer-col", default="answer", help="column with the answer (default answer)")
    ap.add_argument("--map", action="append", default=[], metavar="LABEL=very|somewhat|not|na",
                    help="say what a non-standard answer label means; repeat for each label")
    ap.add_argument("--id-col", default="", help="respondent id column; duplicates are refused")
    ap.add_argument("--segment", default="", help="comma-separated columns to break the result down by")
    ap.add_argument("--usage-col", default="", help="numeric usage column (sessions, bookings, files...)")
    ap.add_argument("--min-usage", type=float, default=None,
                    help="leave out respondents below this usage: not yet able to judge the core feature")
    ap.add_argument("--benefit-col", default="", help="coded main benefit (one code per respondent)")
    ap.add_argument("--who-col", default="", help="coded 'who is this for' answer")
    ap.add_argument("--alt-col", default="", help="coded 'what would you use instead' answer")
    ap.add_argument("--text-col", default="", help="free-text column; quotes from the very disappointed are printed")
    ap.add_argument("--lockin-codes", default="switching_cost,sunk_effort",
                    help="benefit codes that mean lock-in rather than value (default switching_cost,sunk_effort)")
    ap.add_argument("--line", default="0.40",
                    help="the line to compare with, as 0.40 or 40%% (default 0.40, a rule of thumb)")
    ap.add_argument("--min-segment", type=int, default=30, help="responses needed to read a segment (default 30)")
    ap.add_argument("--quotes", type=int, default=8, help="quotes to print (default 8)")
    ap.add_argument("--asked", type=int, default=None,
                    help="how many people the survey was sent to, to print the response rate")
    a = ap.parse_args()

    line = parse_share(a.line, "--line")
    if a.min_segment < 10:
        die("--min-segment must be at least 10.")
    if a.quotes < 0:
        die("--quotes cannot be negative.")
    if a.min_usage is not None and (math.isnan(a.min_usage) or math.isinf(a.min_usage) or a.min_usage < 0):
        die("--min-usage must be a number of 0 or more.")
    if a.min_usage is not None and not a.usage_col:
        die("--min-usage needs --usage-col.")
    mapping = {}
    for m in a.map:
        if "=" not in m:
            die(f"--map '{m}' should look like 'Extremely disappointed=very'.")
        lab, _, val = m.rpartition("=")
        val = val.strip().lower()
        if val not in CANON:
            die(f"--map '{m}': the meaning must be one of very, somewhat, not, na.")
        key = norm_label(lab)
        if not key:
            die(f"--map '{m}' has no label before the '='.")
        if key in mapping and mapping[key] != val:
            die(f"--map gives the label '{lab.strip()}' two meanings, {mapping[key]} and {val}. Give each label once.")
        mapping[key] = val
    if a.asked is not None and a.asked <= 0:
        die("--asked must be a whole number above zero: how many people the survey was sent to.")
    lower = lambda s: s.strip().lower()
    seg_cols = [lower(s) for s in a.segment.split(",") if s.strip()]
    opt = {k: lower(v) for k, v in (("id", a.id_col), ("usage", a.usage_col), ("benefit", a.benefit_col),
                                     ("who", a.who_col), ("alt", a.alt_col), ("text", a.text_col)) if v}
    ans_col = lower(a.answer_col)
    required = [ans_col] + seg_cols + list(opt.values())
    rows = read_table(a.responses, required)
    if a.asked is not None and a.asked < len(rows):
        die(f"--asked is {a.asked:,} but the file has {len(rows):,} responses; give the number the survey was sent to.")
    lockin ={c.strip().lower() for c in a.lockin_codes.split(",") if c.strip()}

    # classify, validate
    seen, unknown = {}, OrderedDict()
    recs = []
    blank = 0
    for ln, r in rows:
        if "id" in opt:
            rid = r[opt["id"]]
            if not rid:
                die(f"Line {ln}: {opt['id']} is blank.")
            if rid in seen:
                die(f"Line {ln}: respondent {rid} also appears on line {seen[rid]}. Remove duplicates first.")
            seen[rid] = ln
        raw = r[ans_col]
        if not raw:
            blank += 1
            continue
        cls = classify(raw, mapping)
        if cls is None:
            unknown.setdefault(raw, ln)
            continue
        usage = parse_number(r[opt["usage"]], ln, opt["usage"]) if "usage" in opt and r[opt["usage"]] else None
        recs.append({"cls": cls, "usage": usage, "row": r, "line": ln})
    if unknown:
        shown = "; ".join(f"'{k}' (line {v})" for k, v in list(unknown.items())[:5])
        die(f"Answer labels not recognised: {shown}. Say what each means with --map \"label=very\" "
            "(or somewhat, not, na). The script does not guess.")

    na = [x for x in recs if x["cls"] == "na"]
    judged = [x for x in recs if x["cls"] != "na"]
    no_usage = low_usage = 0
    if a.min_usage is not None:
        kept = []
        for x in judged:
            if x["usage"] is None:
                no_usage += 1
            elif x["usage"] < a.min_usage:
                low_usage += 1
            else:
                kept.append(x)
    else:
        kept = judged
    n = len(kept)
    k = sum(1 for x in kept if x["cls"] == "very")
    z95 = ND.inv_cdf(0.975)

    print("# Must-have survey read-out\n")
    line_s = pct(line).replace(".0%", "%")

    # overall
    ov, lo, hi = verdict(k, n, line, z95, MIN_OVERALL)

    # segments
    seg_results = []
    for col in seg_cols:
        groups = OrderedDict()
        for x in kept:
            v = x["row"][col] or "(blank)"
            g = groups.setdefault(v, [0, 0])
            g[0] += 1
            g[1] += x["cls"] == "very"
        seg_results.append((col, groups))
    n_read = sum(1 for _, g in seg_results for nn, _ in g.values() if nn >= a.min_segment)
    zs = ND.inv_cdf(1 - 0.05 / (2 * max(1, n_read)))
    above = []
    for col, groups in seg_results:
        for v, (nn, kk) in groups.items():
            vk, _, _ = verdict(kk, nn, line, zs, a.min_segment)
            if vk == "above":
                above.append((col, v, nn, kk))

    # lock-in set aside: those respondents stay in the count of responses and stop counting as very disappointed
    lk_rows = []
    seg_lk = {}     # (column, value) -> (lock-in answers, very disappointed, verdict with lock-in set aside)
    if "benefit" in opt:
        def is_lk(x):
            return x["cls"] == "very" and x["row"][opt["benefit"]].strip().lower() in lockin
        lk_all = sum(1 for x in kept if is_lk(x))
        adj = verdict(k - lk_all, n, line, z95, MIN_OVERALL)
        lk_rows.append(("overall", n, k, lk_all, adj, ov, False))
        for col, v, nn, kk in above:
            lk = sum(1 for x in kept if is_lk(x) and (x["row"][col] or "(blank)") == v)
            adj_seg = verdict(kk - lk, nn, line, zs, a.min_segment)
            lk_rows.append((f"{col} = {v}", nn, kk, lk, adj_seg, "above", True))
            seg_lk[(col, v)] = (lk, kk, adj_seg[0])

    def holds(col, v):
        # still clearly above the line once lock-in answers are set aside (or lock-in was not coded)
        return (col, v) not in seg_lk or seg_lk[(col, v)][2] == "above"

    print("## Verdict\n")
    if ov == "small":
        print(f"**Overall: {vword('small', line)}.** {n} usable responses; the overall share needs at least "
              f"{MIN_OVERALL}, and segments need {a.min_segment} each.\n")
    else:
        print(f"**Overall: {vword(ov, line)}.** {pct(k / n)} of {n} respondents would be very disappointed "
              f"(95% interval {pct(lo)} to {pct(hi)}).")
        if above:
            names = ", ".join(f"{c} = {v} ({pct(kk / nn)} of {nn})" for c, v, nn, kk in above)
            print(f"**Segments {vword('above', line)}:** {names}. Look at who these users are and what they "
                  "value before changing anything for everyone else.")
        elif seg_cols:
            print(f"No segment is {vword('above', line)} once intervals are corrected for the {n_read} segments read.")
        for name, nn, kk, lk, (vk2, l2, h2), vk1, _ in lk_rows:
            if name == "overall":
                print(f"With lock-in answers set aside ({lk} respondents): {pct((kk - lk) / nn)} "
                      f"({pct(l2)} to {pct(h2)}), {vword(vk2, line)}"
                      + (f". **This changes the overall verdict from {vword(vk1, line)}.**" if vk2 != vk1 else
                         "; the verdict does not change."))
            elif vk2 != vk1:
                print(f"With lock-in answers set aside, **{name} moves from {vword(vk1, line)} to {vword(vk2, line)}.**")
        if a.asked and len(rows) / a.asked < 0.2:
            print(f"**Response rate {pct(len(rows) / a.asked)}.** Respondents are probably keener than the people "
                  "who did not answer, so the share is likely an overestimate.")
        print()
    print(f"The {line_s} line is Sean Ellis's rule of thumb from his own experience, not a validated benchmark. "
          "The interval matters more than which side of the line the point falls on.\n")

    print("## Responses\n")
    if a.asked:
        rr = len(rows) / a.asked
        print(f"- Sent to {a.asked:,}; {len(rows):,} responded, a response rate of {pct(rr)}."
              + (" Below about 20%: respondents are probably keener than the rest, so the share is likely an "
                 "overestimate." if rr < 0.2 else ""))
    else:
        print("- Response rate unknown: give --asked (how many the survey was sent to) to read it.")
    print(f"- Rows: {len(rows)}. Blank answers skipped: {blank}.")
    print(f"- No longer use the product (N/A): {len(na)}, left out of the share.")
    if a.min_usage is not None:
        print(f"- Below the usage bar ({opt['usage']} under {a.min_usage:g}): {low_usage}, left out. "
              f"Usage missing: {no_usage}, left out.")
    counts = Counter(x["cls"] for x in kept)
    print(f"- Counted: {n} (very {counts['very']}, somewhat {counts['somewhat']}, not {counts['not']}).\n")
    if ov == "small":
        print("## What this does not show\n")
        print(f"Nothing yet. With fewer than {MIN_OVERALL} responses the interval is too wide to say anything. "
              f"If the share were around 40%, about 100 responses give an interval of roughly plus or minus 10 points; "
              f"about 400 give plus or minus 5.")
        return

    print("## Overall\n")
    p = k / n
    print(f"- Very disappointed: {k} of {n} = **{pct(p)}**, 95% Wilson interval {pct(lo)} to {pct(hi)}.")
    if ov == "above":
        print(f"- The whole interval is above {line_s}: the data are not consistent with a share at or below the line.")
    elif ov == "below":
        print(f"- The whole interval is below {line_s}: the data are not consistent with a share at or above the line.")
    else:
        print(f"- The interval runs from {pct(lo)} to {pct(hi)} and includes {line_s}: these responses cannot say "
              "which side of the line the product is on.")
    nd = needed(p, line)
    if nd is None:
        print(f"- The share is within a point of {line_s}; no practical number of responses would separate them.")
    elif ov == "unclear":
        print(f"- To tell a true share of {pct(p)} from {line_s} you would need about {nd:,} responses (80% power, "
              f"two-sided 95%). You have {n}.")
    else:
        print(f"- For a repeat survey: if the true share is {pct(p)}, about {nd:,} responses give an 80% chance that "
              f"the interval again excludes {line_s}.")
    print()

    # segments
    if seg_results:
        print("## By segment\n")
        print(f"Intervals are simultaneous 95% across the {n_read} segments with at least {a.min_segment} responses "
              f"(Bonferroni, each at {100 * (1 - 0.05 / max(1, n_read)):.2f}%), so one segment clearing the line by "
              "chance is unlikely.\n")
        for col, groups in seg_results:
            print(f"**{col}**\n")
            print("| Segment | Responses | Very disappointed | Share | Interval (95% simult.) | Verdict |")
            print("|---|---|---|---|---|---|")
            for v, (nn, kk) in sorted(groups.items(), key=lambda t: -t[1][0]):
                vk, slo, shi = verdict(kk, nn, line, zs, a.min_segment)
                if vk == "small":
                    print(f"| {v} | {nn} | {kk} | {pct(kk / nn)} | n/a | {vword('small', line)} "
                          f"(needs {a.min_segment}) |")
                else:
                    print(f"| {v} | {nn} | {kk} | {pct(kk / nn)} | {pct(slo)} to {pct(shi)} | {vword(vk, line)} |")
            print()

    # usage bands
    if "usage" in opt:
        with_u = [x for x in kept if x["usage"] is not None]
        if len(with_u) >= 3 * a.min_segment:
            us = sorted(x["usage"] for x in with_u)
            c1, c2 = us[len(us) // 3], us[2 * len(us) // 3]
            if c1 == c2:
                print("## By usage\n\nUsage values are too bunched to split into thirds.\n")
            else:
                bands = [("lowest third", lambda u: u < c1), ("middle third", lambda u: c1 <= u < c2),
                         ("highest third", lambda u: u >= c2)]
                zb = ND.inv_cdf(1 - 0.05 / 6)
                print("## By usage\n")
                print(f"{opt['usage']}: cut at {c1:g} and {c2:g}. Simultaneous 95% intervals across the three bands.\n")
                print("| Band | Responses | Share very disappointed | Interval | Verdict |")
                print("|---|---|---|---|---|")
                shares = []
                for name, f in bands:
                    g = [x for x in with_u if f(x["usage"])]
                    kk = sum(1 for x in g if x["cls"] == "very")
                    vk, blo, bhi = verdict(kk, len(g), line, zb, a.min_segment)
                    if vk == "small":
                        print(f"| {name} | {len(g)} | {pct(kk / len(g)) if g else 'n/a'} | n/a | {vword('small', line)} |")
                    else:
                        shares.append(kk / len(g))
                        print(f"| {name} | {len(g)} | {pct(kk / len(g))} | {pct(blo)} to {pct(bhi)} | {vword(vk, line)} |")
                if len(shares) == 3 and shares[2] - shares[0] > 0.15:
                    print("\nThe share rises steeply with usage. Part of what the survey measures is how much people "
                          "use the product; read the heavy users' reasons, and check the lowest band has really "
                          "reached the core feature.")
                print()
        else:
            print(f"## By usage\n\nToo small to read: needs {3 * a.min_segment} responses with usage.\n")

    # reasons
    very = [x for x in kept if x["cls"] == "very"]

    def tab(colkey, title):
        col = opt[colkey]
        codes = [x["row"][col].strip().lower() for x in very if x["row"][col].strip()]
        print(f"**{title}** ({col}, {len(codes)} of {len(very)} very disappointed answered)\n")
        if len(codes) < MIN_CODED:
            print(f"Too small to read: needs {MIN_CODED} coded answers.\n")
            return codes
        c = Counter(codes)
        print("| Answer | Count | Share | 95% interval |")
        print("|---|---|---|---|")
        for code, cnt in c.most_common(6):
            blo, bhi = wilson(cnt, len(codes), z95)
            print(f"| {code} | {cnt} | {pct(cnt / len(codes))} | {pct(blo)} to {pct(bhi)} |")
        if len(c) > 6:
            print(f"| (other {len(c) - 6} codes) | {sum(v for _, v in c.most_common()[6:])} | | |")
        print()
        return codes

    if any(key in opt for key in ("benefit", "who", "alt")):
        print("## Why the very disappointed use it\n")
        if "benefit" in opt:
            codes = tab("benefit", "Main benefit")
            c = Counter(codes)
            lk = sum(v for kk2, v in c.items() if kk2 in lockin)
            lk_names = ", ".join(sorted(lockin)) or "none given"
            if len(codes) < MIN_CODED:
                print(f"Lock-in check: too few coded reasons ({len(codes)}) to read the lock-in share of reasons; "
                      "the share with lock-in answers set aside is still shown below.\n")
            else:
                share_lk = lk / len(codes)
                top = c.most_common(1)[0][0]
                if share_lk >= LOCKIN_SHARE or top in lockin:
                    print(f"**Lock-in warning.** {pct(share_lk)} of coded very-disappointed reasons are lock-in "
                          f"({lk_names}). These people would miss the effort they have sunk in or the pain of moving, "
                          f"not the product's value; Ellis's example is a website builder that scored about 90% this "
                          f"way. Judge the survey on the share with lock-in answers set aside, below. Do not read it "
                          "as evidence of product-market fit until the value reasons alone clear the line.\n")
                else:
                    print(f"Lock-in check: {pct(share_lk)} of coded very-disappointed reasons are lock-in "
                          f"({lk_names}), below the {pct(LOCKIN_SHARE)} warning line. Being below the warning line "
                          "does not mean lock-in cannot move a verdict; the table shows whether it does.\n")
            print("| Group | Very disappointed as given | Lock-in answers | Share with lock-in set aside | "
                  "Interval | Verdict | Verdict changes? |")
            print("|---|---|---|---|---|---|---|")
            for name, nn, kk, lkn, (vk2, l2, h2), vk1, simult in lk_rows:
                iv = f"{pct(l2)} to {pct(h2)}{' (simult.)' if simult else ''}" if l2 is not None else "n/a"
                print(f"| {name} | {kk} of {nn} ({pct(kk / nn)}) | {lkn} | {pct((kk - lkn) / nn)} | {iv} | "
                      f"{vword(vk2, line)} | {'**yes**, from ' + vword(vk1, line) if vk2 != vk1 else 'no'} |")
            print("\nSet aside means: respondents whose main benefit is a lock-in code stay in the count of responses "
                  "and stop counting as very disappointed. Uncoded answers count as value. Segment rows use the same "
                  "simultaneous intervals as the segment table; they are shown for every segment above the line.\n")
        if above and "benefit" in opt:
            print(f"**In the segments {vword('above', line)}**\n")
            hdr = "| Segment | Very disappointed | Top benefits |" + (" Top who-for |" if "who" in opt else "") \
                + " Top alternative |"
            print(hdr)
            print("|---" * hdr.count(" |") + "|")

            def top3(grp, key):
                cc = Counter(x["row"][opt[key]].strip().lower() for x in grp if x["row"][opt[key]].strip())
                tot = sum(cc.values())
                return ", ".join(f"{c} {pct(cnt / tot)}" for c, cnt in cc.most_common(3)) if tot else "none coded"

            for col, v, nn, kk in above:
                grp = [x for x in very if (x["row"][col] or "(blank)") == v]
                ta = "n/a"
                if "alt" in opt:
                    ac = Counter(x["row"][opt["alt"]].strip().lower() for x in grp if x["row"][opt["alt"]].strip())
                    if ac:
                        c0, cnt0 = ac.most_common(1)[0]
                        ta = f"{c0} {pct(cnt0 / sum(ac.values()))}"
                print(f"| {col} = {v} | {kk} | {top3(grp, 'benefit')} |"
                      + (f" {top3(grp, 'who')} |" if "who" in opt else "") + f" {ta} |")
            keep = [f"{col} = {v}" for col, v, _, _ in above if holds(col, v)]
            drop = [(col, v) for col, v, _, _ in above if not holds(col, v)]
            print("\nShares within each segment's very-disappointed group. Their quotes are under Their words.")
            if keep:
                print(f"Write the positioning from {', '.join(keep)} first: these are the people for whom the "
                      "product is already a must-have, with lock-in answers set aside.")
            for col, v in drop:
                lk_s, kk_s, vk_s = seg_lk[(col, v)]
                print(f"**Do not position from {col} = {v}.** {lk_s} of its {kk_s} very-disappointed answers "
                      f"({pct(lk_s / kk_s)}) are lock-in; with those set aside it is {vword(vk_s, line)}, so its place "
                      "above the line rests on the pain of leaving, not on the product's value.")
            for col, v, _, _ in above:
                if holds(col, v) and (col, v) in seg_lk and seg_lk[(col, v)][1] and \
                        seg_lk[(col, v)][0] / seg_lk[(col, v)][1] >= LOCKIN_SHARE:
                    lk_s, kk_s, _ = seg_lk[(col, v)]
                    print(f"Lock-in warning for {col} = {v}: {pct(lk_s / kk_s)} of its very-disappointed answers are "
                          "lock-in. It stays above the line with them set aside, but read its benefits with that in "
                          "mind.")
            print()
        if "who" in opt:
            tab("who", "Who they say it is for")
        if "alt" in opt:
            codes = tab("alt", "What they would use instead")
            if len(codes) >= MIN_CODED:
                c = Counter(codes)
                print(f"Most common alternative: {c.most_common(1)[0][0]}. That is the real competitor to position "
                      "against, whatever the category says.\n")

    if "text" in opt and a.quotes:
        print("## Their words\n")

        def print_quotes(group):
            # Most common benefit in this group first, then file order; repeated quotes once.
            quotes = [x for x in group if x["row"][opt["text"]].strip()]
            if "benefit" in opt:
                order = Counter(x["row"][opt["benefit"]].strip().lower() for x in group)
                quotes.sort(key=lambda x: (-order[x["row"][opt["benefit"]].strip().lower()], x["line"]))
            picked, seen_q = [], set()
            for x in quotes:
                key = x["row"][opt["text"]].strip().lower()
                if key in seen_q:
                    continue
                seen_q.add(key)
                picked.append(x)
                if len(picked) >= a.quotes:
                    break
            if not picked:
                print("No free-text answers from the very disappointed.")
            for x in picked:
                q = x["row"][opt["text"]].strip().replace("|", "/")
                if len(q) > 240:
                    q = q[:237] + "..."
                tag = f" ({x['row'][opt['benefit']]})" if "benefit" in opt and x["row"][opt["benefit"]] else ""
                print(f"- \"{q}\"{tag}")
            print()

        for col, v, nn, kk in above:
            note = ("write the positioning from these first" if holds(col, v) else
                    "above the line only while lock-in answers are counted; do not position from these")
            print(f"**{col} = {v}** ({vword('above', line)}; {note})\n")
            print_quotes([x for x in very if (x["row"][col] or "(blank)") == v])
        if above:
            print("**All very disappointed**\n")
        print_quotes(very)
        print("Verbatim from respondents who answered \"very disappointed\". Check them for names or other "
              "personal details before sharing.\n")

    # sensitivity
    print("## Sensitivity\n")
    print("| Input moved | Value | Share | 95% interval | Verdict |")
    print("|---|---|---|---|---|")
    rows_s = []

    def srow(name, val, kk, nn, ln):
        vk, slo, shi = verdict(kk, nn, ln, z95, MIN_OVERALL)
        rows_s.append((name, vk))
        iv = f"{pct(slo)} to {pct(shi)}" if slo is not None else "n/a"
        print(f"| {name} | {val} | {pct(kk / nn) if nn else 'n/a'} | {iv} | {vword(vk, ln)} |")

    srow("main run", "as given", k, n, line)
    for ln2 in (line - 0.05, line + 0.05):
        if 0 < ln2 < 1:
            srow("comparison line", pct(ln2), k, n, ln2)
    srow("N/A answers", "counted as not very disappointed", k, n + len(na), line)
    if lk_rows:
        srow("lock-in answers", "set aside (kept in the count, not very disappointed)", k - lk_rows[0][3], n, line)
    if a.min_usage is not None:
        srow("usage bar", "none (everyone who answered)", sum(1 for x in judged if x["cls"] == "very"), len(judged),
             line)
    elif "usage" in opt:
        with_u = sorted(x["usage"] for x in kept if x["usage"] is not None)
        if with_u:
            med = with_u[len(with_u) // 2]
            sub = [x for x in kept if x["usage"] is not None and x["usage"] >= med]
            srow("usage bar", f"median and above ({med:g})", sum(1 for x in sub if x["cls"] == "very"), len(sub), line)
    changed = sorted({nm for nm, vk in rows_s[1:] if vk != rows_s[0][1]})
    if changed:
        print(f"\nThe verdict is most sensitive to: {', '.join(changed)}. State the choice made and why.")
    else:
        print("\nThe overall verdict does not change across these settings.")

    print("\n## What this does not show\n")
    print("- **A stated feeling, not behaviour.** \"Very disappointed\" predicts nothing on its own; check it against "
          "retention of the same people.")
    print("- **Who answered.** People who reply to surveys are keener than those who do not, and churned users are "
          "usually not asked at all. The share describes respondents, not the user base.")
    print(f"- **The {line_s} line.** It is a rule of thumb from one practitioner's experience, not a validated "
          "threshold. Clearing it does not prove product-market fit; missing it does not disprove it.")
    print("- **Cause.** A segment that scores higher may differ in many ways at once. It is where to look, not proof "
          "that serving it better will lift the rest.")


def _run():
    # Hold the report back until it is complete, so a refusal prints one sentence and nothing else.
    import contextlib
    import io
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            main()
    except SystemExit as e:
        if e.code in (0, None):
            sys.stdout.write(buf.getvalue())
        raise
    sys.stdout.write(buf.getvalue())


if __name__ == "__main__":
    _run()
