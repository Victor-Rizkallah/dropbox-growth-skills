#!/usr/bin/env python3
"""Find the early action that predicts retention, from your own event export.

Standard library only (Python 3.8+). Prints a Markdown read-out to stdout.

INPUT
-----
An event export, one row per event:

    user_id,event,timestamp
    u0001,signup,2026-01-05T09:12:00
    u0001,created_job,2026-01-05T09:20:41
    u0001,sent_quote,2026-01-07T14:02:10
    ...

  timestamp   ISO 8601: 2026-01-05, 2026-01-05 09:12, 2026-01-05T09:12:00,
              with or without a zone (Z, +02:00). Zoned times are converted
              to UTC; unzoned times are taken as they are. A file that mixes
              the two gets a warning, since they can be hours apart.

System events (emails or notifications sent, background syncs) are not the
user doing anything. Name them with --exclude-events and they are left out
of the candidates, the activity totals and the retention definition.

Sign-up is either an event in the file (--signup-event, default "signup") or
a column holding each user's sign-up time on every row (--signup-col).

RETAINED
--------
Either computed from activity: a user is retained if they have any event in
days [--retain-from, --retain-to) after sign-up (default 28 to 56, so weeks 5
to 8). Only users whose whole retention window lies inside the data are
counted; the rest are excluded and the count is printed.

Or supplied: --retained-file users.csv with columns user_id,retained, where
retained is 1/0, true/false or yes/no.

WHAT IT DOES
------------
For every event and count threshold ("did X at least k times in the first
--early-days days") it prints the share of users who reach it, retention
among those who did and did not, the gap with a simultaneous 99% interval
(Bonferroni over every candidate read), the gap among users with similar
total early activity (the activity check), and how well reaching it predicts retention in
both directions. It ranks candidates by

    score = reach x (1 - reach) x (lower end of the activity-adjusted gap)

which is zero for an event nobody does and for one everybody does, and is
largest for an event that many users reach and that still separates
retained from churned users after allowing for keen users doing more of
everything. See SKILL.md for the reasoning.

EXAMPLE
-------
    python activation_finder.py assets/example_events.csv --early-days 7 \\
        --retain-from 28 --retain-to 56
"""
import argparse
import csv
import io
import math
import sys
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from statistics import NormalDist

# Fixed verdict wording. SKILL.md documents each one.
VERDICTS = {
    "found": "Candidate found",
    "rare": "Only rare events clear the bar",
    "activity": "Links do not survive the activity check",
    "unchecked": "Activity check not possible",
    "none": "No event clears the bar",
    "small": "Too small to read",
}
STATUS = {
    "lead": "candidate",
    "rare": "too rare to define activation",
    "activity": "not clear once activity is equal",
    "unchecked": "activity check not possible",
    "negative": "linked to lower retention",
    "nolink": "no clear link",
    "small": "too small to read",
}
# Rows whose activity check could not be run come after every row that was checked.
STATUS_ORDER = ["lead", "rare", "activity", "unchecked", "negative", "nolink", "small"]

MIN_USERS = 200          # eligible users needed before anything is ranked
MIN_EACH_OUTCOME = 25    # retained and not-retained users needed
MIN_CELL = 5             # retained and not-retained in each group of a candidate
FAMILY_ALPHA = 0.01       # chance, across all candidates, of naming one in pure noise
MIN_COVER = 0.5          # share of users the activity check must be able to compare
DETECT_GAP = 0.10        # gap used for "how much data would be enough"
HIGH_BASE = 0.85         # base retention above this suggests a system event counts as a return
THIN_LO = 0.01           # a candidate whose adjusted lower end is below 1 point only just clears
TRUE_WORDS = {"1", "true", "yes", "y", "t"}
FALSE_WORDS = {"0", "false", "no", "n", "f"}

ND = NormalDist()
TZ_SEEN = {"zoned": 0, "plain": 0}  # timestamps read from the file, with and without a zone


def num(n, word, words=None):
    """'1 user', '2 users', '1,200 users'."""
    return f"{n:,} {word if n == 1 else (words or word + 's')}"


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

def read_table(path, required, label):
    try:
        with open(path, "rb") as fb:
            raw = fb.read()
    except FileNotFoundError:
        die(f"{label} file not found: {path}.")
    except OSError as e:
        die(f"Cannot read {label} file {path}: {e.strerror or e}")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        die(f"{path} is not UTF-8 text. Export it as a UTF-8 CSV.")
    if not text.strip():
        die(f"{path} is empty. Expected a header row with: {', '.join(required)}.")
    reader = csv.reader(io.StringIO(text))
    header = None
    out = []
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
                die(f"{path} is missing column(s): {', '.join(missing)}. Found: {', '.join(header)}.")
            if len(set(header)) != len(header):
                dup = sorted({h for h in header if header.count(h) > 1})
                die(f"{path} has the column name(s) {', '.join(dup)} more than once.")
            continue
        line_no = reader.line_num
        if len(r) != len(header):
            die(f"{path} line {line_no} has {len(r)} cells; the header has {len(header)}.")
        out.append((line_no, {h: c.strip() for h, c in zip(header, r)}))
    if not out:
        die(f"{path} has a header but no data rows.")
    return out


def parse_ts(s, path, line, col):
    where = f"{path} line {line}: {col}" if line else col
    t = s.strip()
    if not t:
        die(f"{where} is blank.")
    if t[-1] in "Zz":
        t = t[:-1] + "+00:00"
    try:
        d = datetime.fromisoformat(t)
    except ValueError:
        die(f"{where} '{s}' is not a date-time I can read. "
            "Use ISO 8601, for example 2026-01-05T09:12:00.")
    if line:
        TZ_SEEN["zoned" if d.tzinfo is not None else "plain"] += 1
    if d.tzinfo is not None:
        d = d.astimezone(timezone.utc).replace(tzinfo=None)
    return d


def load_events(a):
    req = [a.user_col, a.event_col, a.time_col] + ([a.signup_col] if a.signup_col else [])
    rows = read_table(a.events, req, "Events")
    events = []
    signup_col = {}
    seen = set()
    dupes = 0
    for line, r in rows:
        u, e = r[a.user_col], r[a.event_col]
        if not u:
            die(f"{a.events} line {line}: {a.user_col} is blank.")
        if not e:
            die(f"{a.events} line {line}: {a.event_col} is blank.")
        ts = parse_ts(r[a.time_col], a.events, line, a.time_col)
        key = (u, e, ts)
        if key in seen:
            dupes += 1
            continue
        seen.add(key)
        events.append((u, e, ts))
        if a.signup_col:
            st = parse_ts(r[a.signup_col], a.events, line, a.signup_col)
            if u in signup_col and signup_col[u] != st:
                die(f"{a.events} line {line}: user {u} has two different sign-up times in "
                    f"{a.signup_col} ({signup_col[u]} and {st}).")
            signup_col[u] = st
    return events, signup_col, dupes


def load_flags(path):
    rows = read_table(path, ["user_id", "retained"], "Retained")
    flags = {}
    for line, r in rows:
        u, v = r["user_id"], r["retained"].lower()
        if not u:
            die(f"{path} line {line}: user_id is blank.")
        if u in flags:
            die(f"{path} line {line}: user {u} appears more than once.")
        if v in TRUE_WORDS:
            flags[u] = True
        elif v in FALSE_WORDS:
            flags[u] = False
        else:
            die(f"{path} line {line}: retained is '{r['retained']}'. Use 1/0, true/false or yes/no; "
                "other labels are not guessed.")
    return flags


# ------------------------------------------------------------------ preparing

def prepare(a, events, signup_col, flags):
    """Per user: sign-up time and a list of (event, days since sign-up)."""
    by_user = defaultdict(list)
    for u, e, ts in events:
        by_user[u].append((e, ts))
    signup = {}
    multi_signup = 0
    if a.signup_col:
        signup = dict(signup_col)
    else:
        names = {e for _, e, _ in events}
        if a.signup_event not in names:
            shown = ", ".join(sorted(names)[:12])
            die(f"No row has the event '{a.signup_event}'. Pass --signup-event with the name your export "
                f"uses for sign-up, or --signup-col. Events found: {shown}.")
        for u, evs in by_user.items():
            s = [ts for e, ts in evs if e == a.signup_event]
            if s:
                signup[u] = min(s)
                if len(s) > 1:
                    multi_signup += 1
    latest = as_of = max(ts for _, _, ts in events)
    if a.as_of:
        as_of = parse_ts(a.as_of, "--as-of", 0, "--as-of")
    users = {}
    no_signup = 0
    before = 0
    for u, evs in by_user.items():
        if u not in signup:
            no_signup += 1
            continue
        s = signup[u]
        acts = []
        for e, ts in evs:
            if e == a.signup_event and not a.signup_col:
                continue
            if e in a.exclude_set:
                continue
            if ts > as_of:
                continue
            dt = (ts - s).total_seconds() / 86400.0
            if dt < 0:
                before += 1
                continue
            acts.append((e, dt))
        users[u] = (s, acts)
    # sign-ups per week, over the sign-ups dated up to the end of the export
    times = sorted(s for s, _ in users.values() if s <= as_of)
    rate = None
    if len(times) >= 2:
        span = (times[-1] - times[0]).total_seconds() / 86400.0
        if span >= 14:
            rate = (len(times) - 1) / (span / 7.0)
    return {"users": users, "as_of": as_of, "latest": latest, "no_signup": no_signup, "before": before,
            "multi_signup": multi_signup, "flags": flags, "signups": times, "rate": rate}


# ------------------------------------------------------------------ statistics

def z_for(m):
    return ND.inv_cdf(1 - FAMILY_ALPHA / (2 * max(1, m)))


def pval(z):
    return 2 * (1 - ND.cdf(abs(z)))


def analyse(prep, a, early_days, min_reach):
    users = prep["users"]
    as_of = prep["as_of"]
    flags = prep["flags"]
    retain_events = a.retain_set or None
    excl = defaultdict(int)
    elig = []  # (user, counts dict, total early events, retained)
    for u, (s, acts) in users.items():
        if flags is not None:
            if u not in flags:
                excl["no retained flag"] += 1
                continue
            if s + timedelta(days=early_days) > as_of:
                excl["early window not over"] += 1
                continue
            ret = flags[u]
        else:
            if s + timedelta(days=a.retain_to) > as_of:
                excl["retention window not over"] += 1
                continue
            ret = any(a.retain_from <= dt < a.retain_to and (retain_events is None or e in retain_events)
                      for e, dt in acts)
        counts = defaultdict(int)
        for e, dt in acts:
            if dt < early_days:
                counts[e] += 1
        elig.append((u, counts, sum(counts.values()), ret))
    if flags is not None:
        missing_users = len(set(flags) - set(users))
        if missing_users:
            excl["in retained file but no sign-up in events"] += missing_users
    N = len(elig)
    Y = sum(1 for x in elig if x[3])
    res = {"N": N, "Y": Y, "excl": dict(excl), "cands": [], "m": 0, "early_days": early_days,
           "min_reach": min_reach}
    if N == 0:
        return res
    res["base"] = Y / N
    if N < MIN_USERS or Y < MIN_EACH_OUTCOME or N - Y < MIN_EACH_OUTCOME:
        res["small"] = True
        return res
    res["small"] = False

    names = sorted({e for x in elig for e in x[1]})
    cands = []
    for e in names:
        prev = None
        for k in a.thr:
            reached = [x[1].get(e, 0) >= k for x in elig]
            n1 = sum(reached)
            if n1 == 0:
                break
            sig = n1
            if sig == prev:
                continue  # identical group to the lower threshold
            prev = sig
            y1 = sum(1 for x, r in zip(elig, reached) if r and x[3])
            n0, y0 = N - n1, Y - y1
            c = {"event": e, "k": k, "n1": n1, "y1": y1, "n0": n0, "y0": y0, "reach": n1 / N}
            ok = (n1 >= a.min_group and n0 >= a.min_group and min(y1, n1 - y1, y0, n0 - y0) >= MIN_CELL)
            c["readable"] = ok
            cands.append((c, reached))
    # total early events, every event included; the busiest 2% share one stratum
    srt = sorted(x[2] for x in elig)
    cap = srt[min(len(srt) - 1, int(0.98 * len(srt)))]
    other = [min(x[2], cap) for x in elig]
    m = sum(1 for c, _ in cands if c["readable"])
    res["m"] = m
    z = z_for(m)
    res["z"] = z
    for c, reached in cands:
        if not c["readable"]:
            c["status"] = "small"
            res["cands"].append(c)
            continue
        r1, r0 = c["y1"] / c["n1"], c["y0"] / c["n0"]
        d = r1 - r0
        se = math.sqrt(r1 * (1 - r1) / c["n1"] + r0 * (1 - r0) / c["n0"])
        c.update(r1=r1, r0=r0, d=d, lo=d - z * se, hi=d + z * se,
                 p_adj=min(1.0, m * pval(d / se)),
                 precision=r1, recall=c["y1"] / Y)
        # activity check: compare users with the same total early activity.
        # Mantel-Haenszel risk difference over exact totals, Sato variance.
        strata = defaultdict(lambda: [0, 0, 0, 0])
        for x, r, o in zip(elig, reached, other):
            s = strata[o]
            if r:
                s[0] += 1
                s[1] += x[3]
            else:
                s[2] += 1
                s[3] += x[3]
        W = num_ = P = Q = 0.0
        covered = 0
        for n1s, y1s, n0s, y0s in strata.values():
            if n1s == 0 or n0s == 0:
                continue
            n = n1s + n0s
            covered += n
            W += n1s * n0s / n
            num_ += (y1s * n0s - y0s * n1s) / n
            P += (n1s * n1s * y0s - n0s * n0s * y1s + n1s * n0s * (n0s - n1s) / 2) / (n * n)
            Q += (y1s * (n0s - y0s) + y0s * (n1s - y1s)) / (2 * n)
        if W > 0 and covered >= MIN_COVER * N:
            ad = num_ / W
            ase = math.sqrt(max(0.0, ad * P + Q)) / W
            c.update(adj=ad, adj_lo=ad - z * ase, adj_hi=ad + z * ase, adj_cov=covered / N)
        else:
            c.update(adj=None, adj_lo=None, adj_hi=None, adj_cov=covered / N)
        basis = c["adj_lo"] if c["adj_lo"] is not None else 0.0
        c["score"] = 100 * c["reach"] * (1 - c["reach"]) * max(0.0, basis)
        if c["hi"] < 0:
            c["status"] = "negative"
        elif c["lo"] <= 0:
            c["status"] = "nolink"
        elif c["adj_lo"] is None:
            c["status"] = "unchecked"
        elif c["adj_lo"] <= 0:
            c["status"] = "activity"
        elif c["reach"] < min_reach:
            c["status"] = "rare"
        else:
            c["status"] = "lead"
        res["cands"].append(c)
    res["cands"].sort(key=lambda c: (STATUS_ORDER.index(c["status"]), -c.get("score", 0),
                                     -abs(c.get("d", 0)), c["event"], c["k"]))
    leads = [c for c in res["cands"] if c["status"] == "lead"]
    res["winner"] = leads[0] if leads else None
    st = {c["status"] for c in res["cands"]}
    if leads:
        res["verdict"] = "found"
    elif "rare" in st:
        res["verdict"] = "rare"
    elif "activity" in st:
        res["verdict"] = "activity"
    elif "unchecked" in st:
        res["verdict"] = "unchecked"
    else:
        res["verdict"] = "none"
    return res


def needed_users(base, m, reach):
    """Users needed so a DETECT_GAP gap at this reach has 80% power after correction."""
    p = min(max(base, 0.05), 0.95)
    za = z_for(m)
    zb = ND.inv_cdf(0.80)
    # two groups of sizes reach*N and (1-reach)*N
    var = p * (1 - p) * (1 / reach + 1 / (1 - reach))
    return int(math.ceil((za + zb) ** 2 * var / DETECT_GAP ** 2))


# ------------------------------------------------------------------ printing

def pct(x):
    return f"{100 * x:.1f}%"


def pts(x):
    return f"{100 * x:+.1f}"


def fmt_score(s):
    # a positive score that rounds to 0.00 is shown as such, so it is not read as zero
    return "< 0.01" if 0 < s < 0.005 else f"{s:.2f}"


def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def label(c, early_days):
    t = "at least once" if c["k"] == 1 else f"at least {c['k']} times"
    return f"`{c['event']}` {t} in the first {early_days:g} days"


def short(c):
    return f"{c['event']} >= {c['k']}"


def main():
    ap = argparse.ArgumentParser(
        description="Find the early action that predicts retention in an event export. "
                    "Prints Markdown. Correlation only: the read-out ends with the experiment that tests cause.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__.split("EXAMPLE")[0])
    ap.add_argument("events", help="CSV of events: user_id,event,timestamp (column names can be changed below)")
    ap.add_argument("--early-days", type=float, default=7,
                    help="window after sign-up in which candidate actions are counted (days, default 7)")
    ap.add_argument("--retain-from", type=float, default=28,
                    help="retained = any event from this many days after sign-up (default 28)")
    ap.add_argument("--retain-to", type=float, default=56,
                    help="... up to but not including this many days (default 56)")
    ap.add_argument("--retain-events", default="",
                    help="comma-separated events that count as activity for retention (default: any event)")
    ap.add_argument("--exclude-events", default="",
                    help="comma-separated system events (emails or notifications sent, background syncs) to leave "
                         "out of the candidates, the activity totals and the retention definition")
    ap.add_argument("--retained-file", default="",
                    help="CSV user_id,retained (1/0, true/false, yes/no) to use instead of activity")
    ap.add_argument("--signup-event", default="signup", help="event name that marks sign-up (default signup)")
    ap.add_argument("--signup-col", default="", help="column with each user's sign-up time, instead of an event")
    ap.add_argument("--as-of", default="", help="date the export ends (default: latest timestamp in it)")
    ap.add_argument("--thresholds", default="1,2,3,5", help="count thresholds to try per event (default 1,2,3,5)")
    ap.add_argument("--min-reach", type=float, default=0.10,
                    help="smallest share of users who must reach an event for it to be named (default 0.10)")
    ap.add_argument("--min-group", type=int, default=50,
                    help="fewest users on each side (reached / not reached) for a candidate to be read (default 50)")
    ap.add_argument("--top", type=int, default=15, help="rows to show in the ranked table (default 15)")
    ap.add_argument("--user-col", default="user_id")
    ap.add_argument("--event-col", default="event")
    ap.add_argument("--time-col", default="timestamp")
    a = ap.parse_args()

    for name in ("early_days", "retain_from", "retain_to", "min_reach"):
        v = getattr(a, name)
        if math.isnan(v) or math.isinf(v):
            die(f"--{name.replace('_', '-')} must be a number.")
    if a.early_days <= 0:
        die("--early-days must be greater than zero.")
    if not 0 < a.min_reach < 1:
        die("--min-reach is a share between 0 and 1, for example 0.10.")
    if a.min_group < 10:
        die("--min-group must be at least 10.")
    try:
        a.thr = sorted({int(t) for t in a.thresholds.split(",") if t.strip()})
    except ValueError:
        die("--thresholds must be whole numbers separated by commas, for example 1,2,3,5.")
    if not a.thr or a.thr[0] < 1:
        die("--thresholds must be whole numbers of 1 or more.")
    a.user_col, a.event_col, a.time_col = (x.strip().lower() for x in (a.user_col, a.event_col, a.time_col))
    a.signup_col = a.signup_col.strip().lower()
    if not a.retained_file:
        if a.retain_from < a.early_days:
            die(f"--retain-from ({a.retain_from:g}) is inside the early window ({a.early_days:g} days). "
                "The retention window must start after the early window ends, or early actions count twice.")
        if a.retain_to <= a.retain_from:
            die("--retain-to must be later than --retain-from.")

    if a.top < 1:
        die("--top must be at least 1.")
    if a.retained_file and a.retain_events.strip():
        die("--retain-events has no effect with --retained-file, which already says who is retained; drop one of them.")
    events, signup_col, dupes = load_events(a)
    names_in_file = sorted({e for _, e, _ in events})
    user_names = [n for n in names_in_file if a.signup_col or n != a.signup_event]

    def event_list(text, flag):
        asked = [x.strip() for x in text.split(",") if x.strip()]
        unknown = [x for x in asked if x not in names_in_file]
        if unknown:
            shown = ", ".join(user_names[:20]) + (f" and {len(user_names) - 20} more" if len(user_names) > 20 else "")
            die(f"{flag} names {', '.join(unknown)}, which no row of {a.events} has (names must match exactly, "
                f"including case); the events in the file are: {shown}.")
        return set(asked)

    a.retain_set = event_list(a.retain_events, "--retain-events")
    a.exclude_set = event_list(a.exclude_events, "--exclude-events")
    if a.exclude_set and not a.signup_col and a.signup_event in a.exclude_set:
        die(f"--exclude-events includes the sign-up event '{a.signup_event}', which the script needs to place users in time.")
    if a.retain_set & a.exclude_set:
        die(f"{', '.join(sorted(a.retain_set & a.exclude_set))} is in both --retain-events and --exclude-events; "
            "an event cannot both count as the user returning and be left out as a system event.")
    if a.exclude_set and not [n for n in user_names if n not in a.exclude_set]:
        die("--exclude-events leaves no user events to analyse; name only the system events.")
    excluded_rows = sum(1 for _, e, _ in events if e in a.exclude_set)
    flags = load_flags(a.retained_file) if a.retained_file else None
    prep = prepare(a, events, signup_col, flags)
    res = analyse(prep, a, a.early_days, a.min_reach)

    if res["N"] == 0:
        excl = res["excl"]
        if flags is not None and excl.get("no retained flag", 0) == len(prep["users"]):
            die(f"None of the users in {a.events} appears in {a.retained_file}; check that both files use the same user ids.")
        need = a.early_days if flags is not None else a.retain_to
        first = prep["signups"][0] if prep["signups"] else None
        seen = (f"the earliest sign-up is {first:%Y-%m-%d}" if first is not None
                else "no sign-up falls on or before that date")
        die(f"No user has a complete window: the export ends {prep['as_of']:%Y-%m-%d} and a user needs "
            f"{need:g} days after sign-up inside it, but {seen}; export a longer period, shorten the windows "
            f"(--retain-to{', --early-days' if flags is not None else ''}), or check --as-of.")

    if flags is not None:
        ret_def = f"the flag in {a.retained_file}"
    else:
        what = f"any of {', '.join(sorted(a.retain_set))}" if a.retain_set else "any event"
        ret_def = f"{what} between day {a.retain_from:g} and day {a.retain_to:g} after sign-up"

    print("# Activation event read-out\n")
    v = VERDICTS[res.get("verdict", "small")] if not res.get("small", True) else VERDICTS["small"]
    print("## Verdict\n")
    lopsided = res["small"] and res["N"] >= MIN_USERS
    if lopsided:
        few_left = res["N"] - res["Y"] < MIN_EACH_OUTCOME
        print(f"**Cannot rank: the retention definition does not separate users.** {res['Y']:,} of {res['N']:,} count as retained ({pct(res['base'])}), "
              f"so fewer than {MIN_EACH_OUTCOME} are on the other side and there is nothing to compare. More users "
              "will not fix this; the retention definition will. "
              + ("Almost everyone counts as coming back, which usually means a system event (an email or "
                 "notification sent, a background sync) is being read as a return: name it in --exclude-events, or "
                 "count only core actions with --retain-events."
                 if few_left else
                 "Almost nobody counts as coming back: check that the retention window is not too late or too "
                 "narrow for this product, and that --retain-events names events users really repeat.") + "\n")
    elif res["small"]:
        need = needed_users(res["base"], 20, 0.5)
        print(f"**{v}.** {num(res['N'], 'eligible user')}, {res['Y']:,} retained. Ranking needs at least "
              f"{MIN_USERS} users with at least {MIN_EACH_OUTCOME} retained and {MIN_EACH_OUTCOME} not retained. "
              f"To detect a {100 * DETECT_GAP:.0f}-point retention gap for an event half of users reach, across "
              f"about 20 candidates, plan for about {need:,} users with a complete retention window.\n")
        short_by = need - res["N"]
        if prep["rate"] and short_by > 0:
            wk = short_by / prep["rate"]
            print(f"At the export's rate of about {prep['rate']:,.0f} sign-ups a week, the {short_by:,} users "
                  f"still needed are about {wk:,.0f} weeks ({wk * 7 / 30.44:,.1f} months) of sign-ups, plus the "
                  f"{(a.early_days if flags is not None else a.retain_to):g}-day window for the last of them "
                  "to finish.\n")
    elif res["verdict"] == "found":
        w = res["winner"]
        print(f"**{v}:** {label(w, res['early_days'])}. Reached by {pct(w['reach'])} of users; "
              f"retention {pct(w['r1'])} if reached against {pct(w['r0'])} if not. "
              "This is a correlation. Treat it as the hypothesis to test, not as the activation event.\n")
    elif res["verdict"] == "rare":
        print(f"**{v}.** Something separates retained users, but fewer than {pct(res['min_reach'])} of users "
              "reach it. That describes your keenest users rather than a step most users can take. "
              "Look at what those users did before it.\n")
    elif res["verdict"] == "unchecked":
        print(f"**{v}.** Some events separate retained from churned users, but fewer than half of users have an "
              "equally active counterpart on the other side, so the event cannot be told apart from overall activity. "
              "Treat them as signs of keen users until an experiment says otherwise.\n")
    elif res["verdict"] == "activity":
        print(f"**{v}.** Events that look linked to retention stop looking linked once overall early activity "
              "is held constant. Keen users do everything more. No single event stands out from how much users did overall.\n")
    else:
        print(f"**{v}.** No event and threshold separates retained from churned users clearly enough after "
              f"correcting for the {res['m']} candidates tried.\n")
    if flags is None and res["base"] > HIGH_BASE:
        which = ("check that none of the --retain-events is sent by the system rather than done by the user"
                 if a.retain_set else
                 "name such events with --exclude-events, or count only core events with --retain-events")
        print(f"**Warning:** {pct(res['base'])} of users count as retained, which is unusually high. It often means "
              "a system event (an email or notification sent, a background sync) is being counted as the user "
              f"coming back: {which}, and rerun before trusting anything below.\n")
    if TZ_SEEN["zoned"] and TZ_SEEN["plain"]:
        zn, pn = TZ_SEEN["zoned"], TZ_SEEN["plain"]
        print(f"**Warning:** {num(zn, 'timestamp')} in the file {'carries' if zn == 1 else 'carry'} a time zone and "
              f"{pn:,} {'does' if pn == 1 else 'do'} not. Zoned times were converted to UTC and the rest taken as they are, so the "
              "two kinds can be hours apart. Export every timestamp in one form if events near a window's edge "
              "matter.\n")

    print("## Data\n")
    print(f"- Users with a complete window: {res['N']:,}. Retained: {res['Y']:,} ({pct(res['base'])}).")
    print(f"- Early window: first {res['early_days']:g} days after sign-up. Retained means {ret_def}.")
    print(f"- Export ends {prep['as_of']:%Y-%m-%d %H:%M}"
          f"{' (from --as-of)' if a.as_of else ' (latest timestamp in the file)'}.")
    if prep["as_of"] > prep["latest"]:
        print(f"- **Warning: --as-of is after the last event in the file ({prep['latest']:%Y-%m-%d %H:%M}).** Users "
              "whose retention window runs past the file's last event are counted as not retained although nothing "
              "was recorded for them. Drop --as-of unless the export really is complete to that date.")
    if prep["rate"]:
        su = prep["signups"]
        print(f"- Sign-ups: {len(su):,} from {su[0]:%Y-%m-%d} to {su[-1]:%Y-%m-%d}, about {prep['rate']:,.0f} a week "
              "(use this for an experiment's run length).")
    if a.exclude_set:
        print(f"- Left out as system events (--exclude-events): {', '.join(sorted(a.exclude_set))}, "
              f"{num(excluded_rows, 'row')}. They count neither as candidates, nor in activity totals, nor as a return.")
    for k2, n2 in sorted(res["excl"].items()):
        print(f"- Excluded, {k2}: {num(n2, 'user')}.")
    if prep["no_signup"]:
        print(f"- Excluded, no sign-up found: {num(prep['no_signup'], 'user')}.")
    if prep["before"]:
        print(f"- Ignored {num(prep['before'], 'event')} dated before the user's sign-up.")
    if prep["multi_signup"]:
        print(f"- {num(prep['multi_signup'], 'user')} {'has' if prep['multi_signup'] == 1 else 'have'} more than "
              "one sign-up event; the earliest is used.")
    if dupes:
        print(f"- Ignored {num(dupes, 'exact duplicate row')} (same user, event and time).")
    if res["small"]:
        print("\n## What this does not show\n")
        print(("Nothing yet: with nearly every user on one side of the retention definition there is nothing to "
               "rank. Fix the definition and re-run. "
               if lopsided else
               "Nothing yet: the sample is too small to rank events without finding patterns in noise. ")
              + "Meanwhile run the five-person first-run test, which needs no volume.")
        return

    m, z = res["m"], res["z"]
    if m == 0:
        print(f"- Candidates read: 0. No event and threshold has at least {a.min_group} users on each side "
              f"(--min-group) with {MIN_CELL} retained and not retained on each, so nothing could be compared. "
              "Lower --min-group only if the groups are still large enough to read, or collect more users.")
        print("\n## What this does not show\n")
        print("Nothing was ranked. Run the five-person first-run test, which needs no volume.")
        return
    print(f"- Candidates read: {m} (events x thresholds {','.join(map(str, a.thr))}). Intervals are simultaneous "
          f"{100 * (1 - FAMILY_ALPHA):.0f}% across all {m} (Bonferroni, each at {100 * (1 - FAMILY_ALPHA / m):.3f}%), so "
          f"pure noise names a candidate at most {100 * FAMILY_ALPHA:.0f}% of the time. p-values are Bonferroni-adjusted; "
          f"the bar is p (adj.) below {FAMILY_ALPHA:g}.")
    print("- Activity check (adjusted gap): the same comparison among users with the same total number of early "
          "events, this one included, pooled across totals (Mantel-Haenszel). It asks whether users who spent their "
          "early activity on this event retain better than equally active users who did not. It needs at least "
          f"{100 * MIN_COVER:.0f}% of users to have a counterpart at the same total.")
    print(f"- A candidate needs {a.min_group} users on each side and {MIN_CELL} retained and not retained on each "
          f"side to be read; to be named it must clear the corrected bar, survive the activity check, and be "
          f"reached by at least {pct(res['min_reach'])} of users.\n")

    print("## Ranked candidates\n")
    print("Score = reach x (1 - reach) x lower end of the activity-adjusted gap, x 100. "
          "Gaps are in percentage points.\n")
    print("| Rank | Candidate | Reach | Retained if reached | Retained if not | Gap (99% simult.) | "
          "Adj. gap (99% simult.) | Precision | Recall | p (adj.) | Score | Status |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|")
    shown = [c for c in res["cands"] if c["status"] != "small"][:a.top]
    for i, c in enumerate(shown, 1):
        adj = (f"{pts(c['adj'])} ({pts(c['adj_lo'])} to {pts(c['adj_hi'])})"
               if c["adj"] is not None else "not computable")
        print(f"| {i} | {short(c)} | {pct(c['reach'])} | {pct(c['r1'])} | {pct(c['r0'])} | "
              f"{pts(c['d'])} ({pts(c['lo'])} to {pts(c['hi'])}) | {adj} | {pct(c['precision'])} | "
              f"{pct(c['recall'])} | {fmt_p(c['p_adj'])} | {fmt_score(c['score'])} | {STATUS[c['status']]} |")
    rest = len([c for c in res["cands"] if c["status"] != "small"]) - len(shown)
    if rest > 0:
        print(f"\n{num(rest, 'more candidate')} read but not shown (raise --top to see them).")
    if any(c["status"] == "unchecked" for c in res["cands"]):
        print("\nRows whose activity check was not possible are ranked below every row that clears the raw bar "
              "and was checked: "
              "a raw gap that could not be checked is weaker evidence than one that was.")
    small = [c for c in res["cands"] if c["status"] == "small"]
    if small:
        names = ", ".join(short(c) + f" ({num(c['n1'], 'user')})" for c in small[:10])
        more = f" and {len(small) - 10} more" if len(small) > 10 else ""
        print(f"\nToo small to read ({len(small)}): {names}{more}. Each side needs {a.min_group} users.")
    print("\nPrecision: of users who reached it, the share retained. Recall: of retained users, the share who "
          "reached it. A good activation definition has both reasonably high.")
    partly = [c for c in res["cands"] if c["status"] == "lead" and c["adj"] is not None and c["adj"] < 0.5 * c["d"]]
    for c in partly:
        print(f"\nNote: for {short(c)}, the gap more than halves once activity is held constant "
              f"({pts(c['d'])} to {pts(c['adj'])} points). Part of its link is keen users doing more of everything.")
    thin = [c for c in res["cands"] if c["status"] == "lead" and c["adj_lo"] < THIN_LO]
    for c in thin:
        print(f"\nNote: {short(c)} only just survives the activity check (the lower end of its adjusted gap is "
              f"{100 * c['adj_lo']:+.2f} points), so its score is close to zero. It meets the rule for a candidate, "
              "but treat it as much weaker evidence than a row with a clearly positive score.")
    # the decoy: the largest raw gap among rows that clear the raw bar but are not candidates
    decoys = [c for c in res["cands"] if c["status"] in ("activity", "unchecked", "rare")]
    why = {"activity": "it fails the activity check ({adj} once activity is held constant)",
           "unchecked": "its activity check could not be run (too few equally active users on the other side), "
                        "so it may only mark keen users",
           "rare": "it survives the activity check ({adj} once activity is held constant) but is reached by too "
                   "few users to define activation"}
    if decoys:
        f0 = max(decoys, key=lambda c: c["d"])
        adj = pts(f0["adj"]) if f0["adj"] is not None else ""
        failed = [c for c in decoys if c["status"] == "activity"]
        f1 = max(failed, key=lambda c: c["d"]) if failed and f0["status"] != "activity" else None
        print(f"\nLargest raw gap that is not a candidate: {short(f0)}, {pts(f0['d'])} points raw; "
              f"{why[f0['status']].format(adj=adj)}." + ("" if f1 else " Do not reward or optimise for it."))
        if f1:
            print(f"\nLargest raw gap that was checked and fails the activity check: {short(f1)}, {pts(f1['d'])} "
                  f"points raw, {pts(f1['adj'])} once activity is held constant. Do not reward or optimise for "
                  "either.")

    # sensitivity
    print("\n## Sensitivity\n")
    rows = []
    variants = []
    for ed in sorted({max(1.0, round(a.early_days / 2)), a.early_days,
                      min(a.early_days * 2, a.retain_from if not a.retained_file else a.early_days * 2)}):
        variants.append(("early window", f"{ed:g} days", ed, a.min_reach))
    for mr in sorted({0.05, a.min_reach, 0.20}):
        if mr != a.min_reach:
            variants.append(("minimum reach", pct(mr), a.early_days, mr))
    base_name = short(res["winner"]) if res["winner"] else "none"
    changed = set()
    for kind, shown_val, ed, mr in variants:
        r2 = res if (ed == a.early_days and mr == a.min_reach) else analyse(prep, a, ed, mr)
        if r2.get("small", True):
            w2 = "too small to read"
        else:
            w2 = short(r2["winner"]) if r2["winner"] else "none"
        same = (w2 == base_name)
        if not same:
            changed.add(kind)
        rows.append((kind, shown_val, VERDICTS[r2["verdict"]] if not r2.get("small", True) else VERDICTS["small"],
                     w2, "same" if same else "different"))
    print("| Input moved | Value | Verdict | Top candidate | Against the main run |")
    print("|---|---|---|---|---|")
    for r in rows:
        print("| " + " | ".join(r) + " |")
    if changed:
        print(f"\nThe conclusion is most sensitive to: {', '.join(sorted(changed))}. "
              "Report the setting you chose and why, and do not pick the setting that gives the answer you hoped for.")
    else:
        print("\nThe top candidate does not change across these settings.")

    if res["verdict"] == "none":
        need = needed_users(res["base"], m, 0.3)
        print(f"\nAbsence of a link is not proof of none. With {m} candidates, detecting a "
              f"{100 * DETECT_GAP:.0f}-point gap for an event 30% of users reach takes about {need:,} users "
              f"(80% power, corrected). You have {res['N']:,}.")

    print("\n## What this does not show\n")
    print("- **This is correlation.** Users chose whether to do each action. Nothing here shows that doing it "
          "causes retention.")
    print("- **The obvious confounder is keenness.** Users who meant to adopt the product do everything more, "
          "so every frequent action looks predictive. The activity-adjusted gap removes some of this; it cannot "
          "remove motivation you do not log. It can also hide a real effect if the action itself drives later "
          "activity, so read a shrinking gap as a warning, not proof.")
    target = f"`{res['winner']['event']}`" if res["winner"] else "the candidate"
    print(f"- **The test of cause:** randomly assign new users to a version of the first run that pushes them "
          f"toward {target} (a prompt, a default, a removed step) and a control. Measure, per arm, the share who "
          f"reach it and retention on the same definition as here. If the push raises reach but retention does "
          f"not move, the action was a marker of keen users, not a lever. Size the test so the expected retention "
          f"change (the reach increase times the activity-adjusted gap) is detectable.")
    print("- Retention here is one window on one definition. Check that the result holds on a later window "
          "before building rewards on it.")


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
