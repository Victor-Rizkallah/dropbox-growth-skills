#!/usr/bin/env python3
"""An honest account of where sign-ups come from.

Standard library only (Python 3.8+). Output is Markdown on stdout. Three modes.

LEDGER  share of sign-ups by fixed source category, overall and by week or month.

    python source_ledger.py ledger assets/example_signups.csv --map assets/example_source_map.csv
    python source_ledger.py ledger assets/example_signups.csv --map assets/example_source_map.csv --period month

  Sign-up CSV columns: date (YYYY-MM-DD; a time after it, as in
  2026-10-05 14:03:00 or 2026-10-05T14:03, is ignored), source (the raw label
  from your data; blank means unknown), and optionally signup_id (checked for
  duplicates). Map CSV columns: raw_source, category. A raw_source ending in *
  is a prefix row (ref_* covers ref_abc123); an exact row beats a prefix, and
  the longest prefix wins. Without --map every source must already be one of
  the categories below. A label that is in neither is refused, never guessed.

  Categories: referral_code, in_product_share, paid, press_or_launch_code,
  organic_search, partner, direct_or_unknown.
  direct_or_unknown is never relabelled as word of mouth.

  The change check compares the first and last four full weeks (or two full
  months with --period month), in shares and in mean sign-ups per period.

SURVEY  counts of coded answers to "How did you first hear about us?".

    python source_ledger.py survey assets/example_survey.csv \
        --ledger assets/example_signups.csv --map assets/example_source_map.csv

  Survey CSV columns: answer, count. Answers must be one of:
  friend_or_colleague, shared_with_me, referral_invite, search, ad,
  press_or_review, social_media, community_or_forum, ai_assistant, partner,
  other, dont_remember.
  Give --ledger (with --map) or --tracked-share to compare the survey's
  person-to-person share with what your tracking labels as referral code or
  in-product share. --asked N gives the number of new users who were asked.

GROWTH  implied compound monthly growth, checked against a quoted rate.

    python source_ledger.py growth --start-users 100000 --end-users 4000000 \
        --months 15-16 --quoted-rate 15%-20% --quote-is-floor
    python source_ledger.py growth --counts assets/example_user_counts.csv --quoted-rate 20%

  Counts CSV columns: date, users (cumulative registered users at that date).
  Rates are fractions (0.15) or percentages with the sign (15%); a range is
  written low-high (15%-20%).

Verdicts come from fixed lists, printed with the numbers they rest on.
"""
import argparse
import csv
import datetime as dt
import io
import math
import re
import sys
from collections import Counter, defaultdict

CATS = ["referral_code", "in_product_share", "paid", "press_or_launch_code", "organic_search", "partner",
        "direct_or_unknown"]
ANSWERS = ["friend_or_colleague", "shared_with_me", "referral_invite", "search", "ad", "press_or_review",
           "social_media", "community_or_forum", "ai_assistant", "partner", "other", "dont_remember"]
PERSON = ["friend_or_colleague", "shared_with_me", "referral_invite"]
MIN_TOTAL = 100        # sign-ups or answers before a share is read
MIN_WEEK = 100         # sign-ups in a week (or month) before that period's shares are read
COMPARE = {"week": 4, "month": 2}   # periods in each window of the first-against-last comparison
LEVEL = 0.10           # a weekly count within 10% of the earlier one is "about level"
Z95 = 1.96
SURVEY_VERDICTS = ["too small to read", "untracked word of mouth present", "survey and ledger agree",
                   "survey finds less than tracking", "no tracked share given"]
GROWTH_VERDICTS = ["quote matches the arithmetic", "consistent only as a floor", "quote is below the arithmetic",
                   "quote is above the arithmetic", "too small to read"]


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


# ---------------------------------------------------------------- input helpers

def read_rows(path, required, optional=()):
    try:
        with open(path, "rb") as fb:
            raw = fb.read()
    except OSError as e:
        die(f"Cannot read {path}: {e.strerror or e}.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        die(f"{path} is not UTF-8 text (it may be Latin-1 or another legacy encoding). Export it as a UTF-8 CSV.")
    if not text.strip():
        die(f"{path} is empty. Expected a header row with: {', '.join(required)}.")
    try:
        rows = [r for r in csv.reader(io.StringIO(text, newline="")) if any(c.strip() for c in r)]
    except csv.Error as e:
        die(f"{path} could not be read as CSV ({e}).")
    header = [c.strip().lower() for c in rows[0]]
    if len(header) == 1 and (";" in header[0] or "\t" in header[0]):
        die(f"{path} looks semicolon- or tab-separated (the header is one column). Save it as a comma-separated CSV.")
    missing = [c for c in required if c not in header]
    if missing:
        die(f"{path} is missing column(s): {', '.join(missing)}.")
    if len(rows) == 1:
        die(f"{path} has a header but no data rows.")
    out = []
    for i, r in enumerate(rows[1:], 2):
        if len(r) != len(header):
            die(f"Row {i} of {path} has {len(r)} cells; the header has {len(header)}.")
        d = {header[j]: r[j].strip() for j in range(len(header))}
        d["_row"] = i
        out.append(d)
    return out, header


def parse_date(v, row, path):
    # A time after the date ("2026-10-05 14:03:00", "2026-10-05T14:03Z") is dropped; the date is taken as written.
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})(?:[ T]\d{1,2}:\d{2}(?:[:.+\-Z ].*)?)?", v.strip())
    try:
        if not m:
            raise ValueError
        return dt.date.fromisoformat(m.group(1))
    except ValueError:
        die(f"Row {row} of {path}: date is '{v}', expected YYYY-MM-DD (a time after it is allowed).")


def parse_count(v, col, row, path):
    if "," in v:
        die(f"Row {row} of {path}: {col} is '{v}'. Write whole numbers without commas (1500).")
    try:
        x = float(v)
    except ValueError:
        die(f"Row {row} of {path}: {col} is '{v}', expected a number.")
    if not math.isfinite(x):
        die(f"Row {row} of {path}: {col} is '{v}', expected a finite number.")
    if x < 0:
        die(f"Row {row} of {path}: {col} is {v}; it cannot be negative.")
    if x != int(x):
        die(f"Row {row} of {path}: {col} is {v}; it must be a whole number.")
    return int(x)


def parse_rate(s, flag):
    v = s.strip()
    pct = v.endswith("%")
    core = v[:-1].strip() if pct else v
    if "," in core:
        die(f"{flag} is '{s}'. Use a decimal point, not a comma.")
    try:
        x = float(core)
    except ValueError:
        die(f"{flag} is '{s}', expected a fraction (0.15) or a percentage with the sign (15%).")
    if not math.isfinite(x):
        die(f"{flag} is '{s}', expected a finite number.")
    if pct:
        x /= 100
    return x, pct


def parse_rate_range(s, flag, allow_above_one=False):
    parts = s.split("-") if "-" in s.strip()[1:] else [s]
    if len(parts) > 2:
        die(f"{flag} is '{s}'. Write one rate (15%) or a range (15%-20%).")
    vals = []
    for p in parts:
        x, pct = parse_rate(p, flag)
        if x < 0 or (x > 1 and not allow_above_one) or (x > 1 and not pct):
            if x < 0:
                die(f"{flag} is '{s}'. A rate cannot be negative.")
            die(f"{flag} is '{s}'. Give fractions from 0 to 1 (0.15) or percentages with the sign (15%); "
                "a bare 15 is refused because it is ambiguous.")
        vals.append(x)
    lo, hi = min(vals), max(vals)
    return lo, hi


def wilson(k, n, z=Z95):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def two_prop_p(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    if p in (0, 1):
        return 1.0
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = abs(k1 / n1 - k2 / n2) / se
    return math.erfc(z / math.sqrt(2))


def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


# ---------------------------------------------------------------- ledger

def load_map(path):
    """Exact rows and prefix rows (a raw_source ending in *), both lower-cased."""
    rows, _ = read_rows(path, ["raw_source", "category"])
    m = {}
    for d in rows:
        raw = d["raw_source"].strip().lower()
        cat = d["category"].strip().lower()
        if cat not in CATS:
            die(f"Row {d['_row']} of {path}: category '{d['category']}' is not one of: {', '.join(CATS)}.")
        if not raw:
            die(f"Row {d['_row']} of {path}: raw_source is blank. Blank sources are already direct_or_unknown.")
        if "*" in raw[:-1]:
            die(f"Row {d['_row']} of {path}: raw_source '{d['raw_source']}' has a * before the end. Only a "
                "trailing * is understood (ref_* covers every label starting ref_).")
        if raw == "*":
            die(f"Row {d['_row']} of {path}: raw_source '*' would map every label. Give a prefix before the *.")
        if raw in m and m[raw] != cat:
            die(f"Row {d['_row']} of {path}: raw_source '{d['raw_source']}' is mapped twice, to {m[raw]} and {cat}.")
        m[raw] = cat
    exact = {k: v for k, v in m.items() if not k.endswith("*")}
    prefixes = sorted(((k[:-1], v) for k, v in m.items() if k.endswith("*")), key=lambda t: -len(t[0]))
    return exact, prefixes


def map_label(raw, exact, prefixes):
    """Exact map row, then a category name, then the longest matching prefix row."""
    if raw in exact:
        return exact[raw]
    if raw in CATS:
        return raw
    for pre, cat in prefixes:
        if raw.startswith(pre):
            return cat
    return None


def load_signups(path, map_path, hint=""):
    rows, header = read_rows(path, ["date", "source"])
    exact, prefixes = load_map(map_path) if map_path else ({}, [])
    has_id = "signup_id" in header
    seen = {}
    unmapped = Counter()
    out = []
    for d in rows:
        if has_id:
            sid = d["signup_id"]
            if not sid:
                die(f"Row {d['_row']} of {path}: signup_id is blank.")
            if sid in seen:
                die(f"Row {d['_row']} of {path}: signup_id {sid} already appears on row {seen[sid]}.")
            seen[sid] = d["_row"]
        day = parse_date(d["date"], d["_row"], path)
        raw = d["source"].strip().lower()
        cat = "direct_or_unknown" if raw == "" else map_label(raw, exact, prefixes)
        if cat is None:
            unmapped[d["source"].strip()] += 1
            continue
        out.append((day, cat))
    if unmapped:
        top = ", ".join(f"'{k}' ({v})" for k, v in unmapped.most_common(10))
        more = f" and {len(unmapped) - 10} more (all listed below)" if len(unmapped) > 10 else ""
        msg = (f"{sum(unmapped.values())} sign-ups have a source that is neither mapped nor a category: {top}{more}. "
               + (hint or f"Add each to the map with one of: {', '.join(CATS)}, or cover a family of per-user codes "
                          "with one prefix row such as ref_*. Unknown sources belong in direct_or_unknown, not in "
                          "a guessed channel."))
        if len(unmapped) > 10:
            msg += "\n\nUnmapped labels (sign-ups):\n" + "\n".join(f"{k} ({v})" for k, v in unmapped.most_common())
        die(msg)
    return out


def period_start(d, period):
    return d.replace(day=1) if period == "month" else d - dt.timedelta(days=d.weekday())


def period_end(start, period):
    if period == "month":
        nxt = (start.replace(day=28) + dt.timedelta(days=4)).replace(day=1)
        return nxt - dt.timedelta(days=1)
    return start + dt.timedelta(days=6)


def count_p(k1, days1, k2, days2):
    """Two-sided p for a change in a count rate (Poisson; conditional binomial, normal approximation)."""
    n = k1 + k2
    if n == 0:
        return 1.0
    q = days2 / (days1 + days2)
    se = math.sqrt(n * q * (1 - q))
    return math.erfc(abs(k2 - n * q) / se / math.sqrt(2))


def level(k1, days1, k2, days2):
    """A count is 'about level' if its rate moved by 10% or less, or by no more than chance would allow."""
    r1, r2 = k1 / days1, k2 / days2
    within = abs(r2 - r1) <= LEVEL * r1 if r1 > 0 else r2 == 0
    return within or count_p(k1, days1, k2, days2) >= 0.05


def ledger_counts(signups):
    tot = Counter(c for _, c in signups)
    return tot, len(signups)


def cmd_ledger(a):
    s = load_signups(a.csv, a.map)
    tot, n = ledger_counts(s)
    first, last = min(d for d, _ in s), max(d for d, _ in s)
    print("# Sign-up source ledger\n")
    print(f"{n:,} sign-ups from {first} to {last}.\n")
    print("## Overall\n")
    if n < MIN_TOTAL:
        print(f"**Too small to read.** {n} sign-ups; shares need at least {MIN_TOTAL}. The counts are listed, "
              "not the shares.\n")
        for c in CATS:
            print(f"- {c}: {tot.get(c, 0)}")
        print_does_not_show()
        return
    print("| Category | Sign-ups | Share | 95% interval |")
    print("|---|---|---|---|")
    for c in CATS:
        k = tot.get(c, 0)
        lo, hi = wilson(k, n)
        print(f"| {c} | {k:,} | {k / n:.1%} | {lo:.1%} to {hi:.1%} |")
    unk = tot.get("direct_or_unknown", 0) / n
    p2p = (tot.get("referral_code", 0) + tot.get("in_product_share", 0)) / n
    print(f"\n- **Tracked: {1 - unk:.1%}. Direct or unknown: {unk:.1%}.** The unknown share is reported as unknown. "
          "Some of it is probably word of mouth; how much can only be estimated with a survey (survey mode), "
          "not assumed.")
    print(f"- Tracked person-to-person (referral code plus in-product share): {p2p:.1%}.")
    print("- The interval treats these sign-ups as a sample of the process that produces sign-ups, so it shows how "
          "much a share could move from noise alone.")

    # by period
    per = a.period
    nper = COMPARE[per]
    unit = "week" if per == "week" else "month"
    periods = defaultdict(Counter)
    for d, c in s:
        periods[period_start(d, per)][c] += 1
    print("\n## By week (weeks start on Monday)\n" if per == "week" else "\n## By calendar month\n")
    print(f"| {unit.capitalize()} | Sign-ups | " + " | ".join(CATS) + " |")
    print("|---|---|" + "---|" * len(CATS))
    readable = []
    for w in sorted(periods):
        wc = periods[w]
        wn = sum(wc.values())
        end = period_end(w, per)
        partial = w < first or end > last
        label = w.strftime("%Y-%m") if per == "month" else str(w)
        if wn < MIN_WEEK:
            print(f"| {label} | {wn:,} | " + " | ".join(["Too small to read"] + [""] * (len(CATS) - 1)) + " |")
            continue
        flag = f" (partial {unit})" if partial else ""
        print(f"| {label}{flag} | {wn:,} | " + " | ".join(f"{wc.get(c, 0) / wn:.0%}" for c in CATS) + " |")
        if not partial:
            readable.append((label, wc, (end - w).days + 1))
    small = sum(1 for w in periods if sum(periods[w].values()) < MIN_WEEK)
    if small:
        print(f"\n{small} {unit}(s) have fewer than {MIN_WEEK} sign-ups and are not read. A {unit} needs at least "
              f"{MIN_WEEK} sign-ups for its shares to mean anything"
              + ("; rerun with --period month to pool weeks into calendar months." if per == "week" else
                 "; with months this small, read the overall shares only."))

    print("\n## Did any share change?\n")
    words = {4: "four", 2: "two"}[nper]
    if len(readable) < 2 * nper:
        print(f"**Too small to read.** {len(readable)} full {unit}(s) with at least {MIN_WEEK} sign-ups; comparing "
              f"the first {words} with the last {words} needs at least {2 * nper}, so no comparison is made."
              + (" Partial months at either end of the file are not counted; use weeks for a shorter file."
                 if per == "month" else ""))
    else:
        early, late = readable[:nper], readable[-nper:]
        e, l = Counter(), Counter()
        for _, wc, _ in early:
            e.update(wc)
        for _, wc, _ in late:
            l.update(wc)
        en, ln = sum(e.values()), sum(l.values())
        ed, ld = sum(x[2] for x in early), sum(x[2] for x in late)
        alpha = 0.05 / len(CATS)
        print(f"First {words} full {unit}s ({early[0][0]} on, {en:,} sign-ups) against last {words} ({late[0][0]} on, "
              f"{ln:,} sign-ups). A change in share is reported only if p is below {alpha:.4f} (0.05 split across "
              f"{len(CATS)} categories). Per {unit} is the mean number of sign-ups per {unit} in each window.\n")
        print(f"| Category | First: share | First: per {unit} | Last: share | Last: per {unit} | Change in share | p |")
        print("|---|---|---|---|---|---|---|")
        found = []
        for c in CATS:
            k1, k2 = e.get(c, 0), l.get(c, 0)
            p = two_prop_p(k1, en, k2, ln)
            ch = k2 / ln - k1 / en
            mark = " **changed**" if p < alpha else ""
            print(f"| {c} | {k1 / en:.1%} | {k1 / nper:,.1f} | {k2 / ln:.1%} | {k2 / nper:,.1f} | "
                  f"{ch * 100:+.1f} points | {fmt_p(p)}{mark} |")
            if p < alpha:
                found.append((c, ch, k1, k2))
        print(f"| all sign-ups | 100% | {en / nper:,.1f} | 100% | {ln / nper:,.1f} | | |")
        total_level = level(en, ed, ln, ld)
        if found:
            print()
            for c, ch, k1, k2 in found:
                cnt = f"{k1 / nper:,.1f} to {k2 / nper:,.1f} a {unit}"
                if level(k1, ed, k2, ld):
                    how = ("its own count stayed about level" if k1 and abs(k2 / ld - k1 / ed) <= LEVEL * k1 / ed
                           else "its own count did not change by more than chance would allow")
                    because = ("fell because other sources grew, not because this one shrank" if ch < 0 else
                               "rose because other sources shrank, not because this one grew")
                    why = f"{how} ({cnt}), so the share {because}."
                else:
                    why = f"its count {'rose' if k2 / ld > k1 / ed else 'fell'} too ({cnt})."
                print(f"- **{c}** share {'rose' if ch > 0 else 'fell'} by {abs(ch) * 100:.1f} points; {why}")
            print("\nCheck what changed on those dates (a launch, a tracking fix, a new campaign) before crediting "
                  "anything.")
            # Relabelling: a tracked category up in share, unknown down in count by a similar amount, total flat.
            uk1, uk2 = e.get("direct_or_unknown", 0), l.get("direct_or_unknown", 0)
            unk_drop = uk1 / ed - uk2 / ld
            unk_fell = unk_drop > 0 and not level(uk1, ed, uk2, ld)
            for c, ch, k1, k2 in found:
                rise = k2 / ld - k1 / ed
                if c != "direct_or_unknown" and ch > 0 and rise > 0 and unk_fell and total_level \
                        and 0.5 <= unk_drop / rise <= 2:
                    print(f"\n**{c}** rose by {(k2 - k1) / nper:,.1f} sign-ups a {unit} while direct_or_unknown fell "
                          f"by {(uk1 - uk2) / nper:,.1f} a {unit} and the total did not rise. Part of the rise may be "
                          "relabelling: sign-ups that used to arrive untracked now carry a code. That is not new "
                          "demand.")
        else:
            print("\nNo category's share changed by more than chance would allow.")

    print("\n## Reference: Dropbox, April 2010 (Houston's slide)\n")
    print("35% of daily sign-ups from the referral programme, 20% from shared folders and other viral features, "
          "and about 45% not labelled (our arithmetic). The 20% is a bundle that was never split. Houston said in "
          "2011 that word of mouth was something they could not measure.")
    print_does_not_show()


def print_does_not_show():
    print("\n## What this does not show\n")
    print("- Whether any channel caused its sign-ups. A share of sign-ups is not incremental growth; some referred "
          "or shared sign-ups would have come anyway.")
    print("- What is inside direct or unknown. It is reported as unknown, never as word of mouth.")
    print("- Quality. A category can bring many sign-ups that never activate; join this to activation before ranking "
          "channels.")


# ---------------------------------------------------------------- survey

def cmd_survey(a):
    rows, _ = read_rows(a.csv, ["answer", "count"])
    counts = Counter()
    for d in rows:
        ans = d["answer"].strip().lower()
        if ans not in ANSWERS:
            die(f"Row {d['_row']} of {a.csv}: answer '{d['answer']}' is not one of: {', '.join(ANSWERS)}. "
                "Code free-text answers into these before counting.")
        if ans in counts:
            die(f"Row {d['_row']} of {a.csv}: answer '{ans}' appears twice. Give one row per answer.")
        counts[ans] = parse_count(d["count"], "count", d["_row"], a.csv)
    total = sum(counts.values())
    if total == 0:
        die("Every count is zero; there is nothing to read.")
    dk = counts.get("dont_remember", 0)
    n = total - dk
    tracked = None
    unknown = None
    if a.ledger and a.tracked_share is not None:
        die("Give either --ledger or --tracked-share, not both.")
    if a.ledger:
        hint = "" if a.map else ("Give the label map with --map (the same file as in ledger mode); without it every "
                                 "source must already be a category name.")
        s = load_signups(a.ledger, a.map, hint)
        tot, ln = ledger_counts(s)
        if ln < MIN_TOTAL:
            die(f"The ledger has {ln} sign-ups; at least {MIN_TOTAL} are needed to compare with the survey.")
        tracked = (tot.get("referral_code", 0) + tot.get("in_product_share", 0)) / ln
        unknown = tot.get("direct_or_unknown", 0) / ln
    elif a.tracked_share is not None:
        tracked, _ = parse_rate(a.tracked_share, "--tracked-share")
        if not 0 <= tracked <= 1:
            die(f"--tracked-share is '{a.tracked_share}'. Give a fraction from 0 to 1 (0.42) or a percentage with "
                "the sign (42%); a bare 42 is refused because it is ambiguous.")

    print("# Survey: how did you first hear about us?\n")
    print(f"{total:,} answers; {dk:,} said they do not remember and are left out of the shares, leaving {n:,}.")
    if a.asked:
        rr = total / a.asked
        if rr > 1:
            die(f"--asked is {a.asked:,} but there are {total:,} answers.")
        print(f"Response rate: {rr:.0%} of {a.asked:,} new users asked."
              + (" Below 20%: people who answer may differ from those who do not, usually towards the most engaged."
                 if rr < 0.2 else ""))
    print()
    if n < MIN_TOTAL:
        need = MIN_TOTAL - n
        print(f"**Too small to read.** {n} usable answers; at least {MIN_TOTAL} are needed (about {need} more). "
              "Counts only:\n")
        for k in ANSWERS:
            print(f"- {k}: {counts.get(k, 0)}")
        print(f"\n**Verdict: too small to read.**")
        survey_does_not_show()
        return
    print("| Answer | Count | Share | 95% interval |")
    print("|---|---|---|---|")
    for k in ANSWERS:
        if k == "dont_remember":
            continue
        c = counts.get(k, 0)
        lo, hi = wilson(c, n)
        print(f"| {k} | {c:,} | {c / n:.1%} | {lo:.1%} to {hi:.1%} |")
    pp = sum(counts.get(k, 0) for k in PERSON)
    lo, hi = wilson(pp, n)
    print(f"\n- **Person-to-person, survey estimate** (friend or colleague, shared with me, referral invite): "
          f"{pp / n:.1%} (95% interval {lo:.1%} to {hi:.1%}).")
    if tracked is None:
        print("\n**Verdict: no tracked share given.** Give --ledger or --tracked-share to compare the survey with "
              "what tracking labels as referral code or in-product share.")
        survey_does_not_show()
        return
    gap, glo, ghi = pp / n - tracked, lo - tracked, hi - tracked
    print(f"- Tracked person-to-person (referral code plus in-product share): {tracked:.1%}"
          + (" (from the ledger)." if a.ledger else " (as given)."))
    print(f"- **Gap: {gap * 100:+.1f} points** (95% interval {glo * 100:+.1f} to {ghi * 100:+.1f}). A positive gap is "
          "the survey's estimate of word of mouth that tracking does not see.")
    if unknown is not None:
        print(f"- The ledger's direct or unknown share is {unknown:.1%}.")
    if glo > 0:
        v = "untracked word of mouth present"
        extra = ""
        if unknown is not None and unknown > 0:
            extra = (f" At most, on the point estimate, it could explain about {gap / unknown:.0%} of the unknown "
                     "share, and only if all of the untracked word of mouth were hidden there. Some of it arrives "
                     "as branded search instead, so the word-of-mouth part of unknown is probably smaller."
                     if gap <= unknown else
                     " The gap is larger than the whole unknown share, so the survey and the ledger cannot both be "
                     "right: check whether tracked sign-ups also answered 'a friend' (people often do after "
                     "using a friend's code), or whether the survey reached a different group.")
        why = ("Even the low end of the survey's interval is above the tracked share, so some word of mouth is "
               "arriving untracked." + extra)
    elif ghi < 0:
        v = "survey finds less than tracking"
        why = ("Fewer people name a person than tracking labels as referral or share. Usually the survey's options "
               "or wording steer people elsewhere, or tracking labels more than it should (for example every share "
               "recipient, including ones who already meant to sign up).")
    else:
        v = "survey and ledger agree"
        why = "The interval includes zero: no evidence of untracked word of mouth beyond what tracking already labels."
    print(f"\n**Verdict: {v}.** {why}")
    print("\n## Reference\n")
    print("Dropbox never published a survey-based word-of-mouth share. The '80% of new users from word of mouth' "
          "figure that circulates was LogMeIn's, from Sean Ellis, not Dropbox's.")
    survey_does_not_show()


def survey_does_not_show():
    print("\n## What this does not show\n")
    print("- Memory is unreliable: people name the last touch they remember, which favours friends and search over "
          "ads and press.")
    print("- Who did not answer. A low response rate leans towards engaged users, who are likelier to have come "
          "through a friend.")
    print("- Whether word of mouth is incremental to anything you do. It shows where people say they heard, not why "
          "they signed up.")


# ---------------------------------------------------------------- growth

def cmgr(start, end, months):
    return (end / start) ** (1 / months) - 1


def cmd_growth(a):
    if a.counts and (a.start_users is not None or a.end_users is not None or a.months):
        die("Give either --counts or --start-users/--end-users/--months, not both.")
    print("# Growth-rate check\n")
    spread = None
    if a.counts:
        rows, _ = read_rows(a.counts, ["date", "users"])
        pts = []
        seen = set()
        for d in rows:
            day = parse_date(d["date"], d["_row"], a.counts)
            if day in seen:
                die(f"Row {d['_row']} of {a.counts}: date {day} appears twice.")
            seen.add(day)
            pts.append((day, parse_count(d["users"], "users", d["_row"], a.counts)))
        pts.sort()
        if len(pts) < 2:
            print("**Too small to read.** One dated count; a rate needs at least two.")
            print("\n**Verdict: too small to read.**")
            return
        if pts[0][1] <= 0:
            die("The first count is zero; a growth rate needs a starting count above zero.")
        for (d1, u1), (d2, u2) in zip(pts, pts[1:]):
            if u2 < u1:
                die(f"Users fall from {u1:,} on {d1} to {u2:,} on {d2}. This check expects cumulative registered "
                    "users, which cannot fall. If these are active users, say so in the write-up and use start and "
                    "end figures instead.")
        start, end = pts[0][1], pts[-1][1]
        gaps = [(d2 - d1).days for (d1, _), (d2, _) in zip(pts, pts[1:])]
        monthly = all(27 <= g <= 32 for g in gaps)
        months_lo = months_hi = (len(gaps) if monthly else (pts[-1][0] - pts[0][0]).days / 30.4375)
        if months_lo <= 0:
            die("The first and last dates are the same.")
        print(f"{len(pts)} dated counts from {pts[0][0]} ({start:,}) to {pts[-1][0]} ({end:,}), "
              f"{months_lo:.1f} months"
              + (", one count per calendar month, so each interval is treated as one month.\n" if monthly else
                 "; intervals are scaled to a 30.4-day month.\n"))
        if len(pts) >= 3:
            spread = []
            for (d1, u1), (d2, u2) in zip(pts, pts[1:]):
                m = 1.0 if monthly else (d2 - d1).days / 30.4375
                if m <= 0 or u1 <= 0:
                    continue
                spread.append((d1, d2, cmgr(u1, u2, m)))
    else:
        if a.start_users is None or a.end_users is None or not a.months:
            die("Give --start-users, --end-users and --months (or --counts with a dated CSV).")
        start, end = a.start_users, a.end_users
        for nm, v in (("--start-users", start), ("--end-users", end)):
            if not math.isfinite(v) or v <= 0:
                die(f"{nm} must be a number above zero.")
        parts = a.months.split("-")
        try:
            ms = [float(x) for x in parts]
        except ValueError:
            die(f"--months is '{a.months}'. Give a number (15) or a range (15-16).")
        if len(ms) > 2 or any((not math.isfinite(x)) or x <= 0 for x in ms):
            die(f"--months is '{a.months}'. Give a positive number (15) or a range (15-16).")
        months_lo, months_hi = min(ms), max(ms)
        print(f"From {start:,.0f} to {end:,.0f} users over "
              + (f"{months_lo:g} months." if months_lo == months_hi else f"{months_lo:g} to {months_hi:g} months.")
              + "\n")
    if end < start:
        die("End users are below start users; this check is for growth in cumulative users.")
    hi_rate = cmgr(start, end, months_lo)
    lo_rate = cmgr(start, end, months_hi)
    span = f"{lo_rate:.1%}" if abs(hi_rate - lo_rate) < 5e-4 else f"{lo_rate:.1%} to {hi_rate:.1%}"
    mult = end / start
    print(f"- Multiple: {mult:,.1f} times ({(mult - 1):.0%} increase). This is cumulative growth from every source.")
    if lo_rate == hi_rate:
        print(f"- **Implied compound monthly growth: {lo_rate:.1%}.**")
    else:
        print(f"- **Implied compound monthly growth: {lo_rate:.1%} to {hi_rate:.1%}** (the longer period gives the "
              "lower rate).")
    if spread is not None:
        rates = sorted(r for _, _, r in spread)
        med = rates[len(rates) // 2] if len(rates) % 2 else (rates[len(rates) // 2 - 1] + rates[len(rates) // 2]) / 2
        print(f"- Between consecutive counts ({len(spread)} intervals): lowest "
              f"{rates[0]:.1%}, median {med:.1%}, highest {rates[-1]:.1%}.")
    elif a.counts:
        print("- Between consecutive counts: Too small to read (needs at least three dated counts).")

    verdict = None
    if a.quoted_rate is not None:
        qlo, qhi = parse_rate_range(a.quoted_rate, "--quoted-rate")
        q = lambda x: f"{x:.1%}".replace(".0%", "%")   # one decimal, as quoted (12.4%), without a trailing .0
        qtxt = q(qlo) if qlo == qhi else f"{q(qlo)} to {q(qhi)}"
        print(f"- Quoted rate: {qtxt}{' or more (a floor)' if a.quote_is_floor else ''}.")
        tol = 0.005   # quotes are usually rounded to whole percentages
        if qhi + tol < lo_rate:
            verdict = "consistent only as a floor" if a.quote_is_floor else "quote is below the arithmetic"
            why = (f"The arithmetic gives {span}, above the whole quoted range. "
                   + ("Read as a floor ('or more') the quote holds, but it understates the average."
                      if a.quote_is_floor else
                      "The quote understates growth, or covers a different period, or measures something else "
                      "(active rather than registered users)."))
        elif qlo - tol > hi_rate:
            verdict = "quote is above the arithmetic"
            why = (f"The quote is above the {span} the start and end figures allow. Check "
                   "the period and the base: a peak month is often quoted as a sustained rate.")
            if spread:
                at = [(d1, d2) for d1, d2, r in spread if r >= qlo]
                if len(at) == 1:
                    why += (f" 1 of {len(spread)} intervals reached {q(qlo)} (from {at[0][0]} to {at[0][1]}); the "
                            "quote describes that one, not the whole period.")
                elif at:
                    why += (f" {len(at)} of {len(spread)} intervals reached {q(qlo)} (the first starting {at[0][0]}, "
                            f"the last ending {at[-1][1]}); the quote describes those, not the whole period.")
                else:
                    why += f" No interval reached {q(qlo)}."
        else:
            verdict = "quote matches the arithmetic"
            why = f"The quote overlaps the implied {span}."
        if spread is not None and verdict != "quote is above the arithmetic":
            below = sum(1 for _, _, r in spread if r < qlo)
            if below:
                why += (f" {below} of {len(spread)} intervals ran below {q(qlo)}, so 'sustained' "
                        f"{q(qlo)} would not be accurate.")
        print(f"\n**Verdict: {verdict}.** {why}")
    if spread:
        print("\n| From | To | Monthly rate |")
        print("|---|---|---|")
        for d1, d2, r in spread:
            print(f"| {d1} | {d2} | {r:.1%} |")
    print("\n## Reference: Dropbox's own case\n")
    print("Houston's April 2010 slide gives 100,000 registered users in September 2008 and 4,000,000 in January "
          "2010, '15 mos later', and 'sustained 15-20%+ month-over-month growth'. 40 times over 15 to 16 months is "
          "about 26% to 28% a month (our arithmetic), above the quoted range; TechCrunch reported 22% to 25% in "
          "April 2009 for an earlier window. Read the slide's 15% to 20% as a floor, not an average.")
    print("\n## What this does not show\n")
    print("- What caused the growth. A multiple of users is cumulative from every source; crediting it to one "
          "programme (the '3900%' error) needs the programme's share of sign-ups and a test of incrementality.")
    print("- Active users. Registered users never fall; a product can grow registrations while use shrinks.")


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="mode")
    pl = sub.add_parser("ledger", help="share of sign-ups by source category, overall and by week")
    pl.add_argument("csv", help="sign-ups CSV: date, source (optional signup_id)")
    pl.add_argument("--map", help="CSV mapping raw_source to category; a raw_source ending in * is a prefix row")
    pl.add_argument("--period", choices=["week", "month"], default="week",
                    help="read shares by week (default) or by calendar month; the change check compares the first "
                         "and last four weeks or two months")
    ps = sub.add_parser("survey", help="'how did you first hear about us' answers against tracked sources")
    ps.add_argument("csv", help="survey CSV: answer, count")
    ps.add_argument("--ledger", help="sign-ups CSV for the same period, to compute the tracked share")
    ps.add_argument("--map", help="map CSV for --ledger")
    ps.add_argument("--tracked-share", help="tracked referral-code plus in-product-share share of sign-ups, e.g. 0.42 or 42%%")
    ps.add_argument("--asked", type=int, help="number of new users who were shown the question")
    pg = sub.add_parser("growth", help="implied compound monthly growth against a quoted rate")
    pg.add_argument("--counts", help="CSV of date, users (cumulative)")
    pg.add_argument("--start-users", type=float)
    pg.add_argument("--end-users", type=float)
    pg.add_argument("--months", help="months between start and end: a number or a range such as 15-16")
    pg.add_argument("--quoted-rate", help="rate being checked: 0.2, 20%%, or a range 15%%-20%%")
    pg.add_argument("--quote-is-floor", action="store_true", help="the quote says 'or more' (for example '15-20%%+')")
    a = p.parse_args()
    if a.mode == "ledger":
        cmd_ledger(a)
    elif a.mode == "survey":
        if a.asked is not None and a.asked <= 0:
            die("--asked must be above zero.")
        if a.map and not a.ledger:
            die("--map is only used with --ledger.")
        cmd_survey(a)
    elif a.mode == "growth":
        cmd_growth(a)
    else:
        die("Choose a mode: ledger (sign-ups by source), survey (how-did-you-hear answers) or growth (check a "
            "quoted growth rate). Run with --help to see the options.")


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
