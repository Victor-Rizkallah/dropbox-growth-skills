#!/usr/bin/env python3
"""Plan a gated beta's batch releases, and read invite codes afterwards.

Standard library only (Python 3.8+). Two subcommands. Output is Markdown.

PLAN
----
Week-by-week batch schedule for releasing a waiting list without admitting
more new active users per week than the product and support can absorb.

    python release_plan.py plan --waitlist 18000 --capacity 1500 \
        --invite-join 0.55 --join-active 0.60 --pass-along 2 --pass-accept 0.30 \
        --list-growth 600 --start 2027-01-11 --max-weeks 26

  --waitlist      people on the list now
  --capacity      new ACTIVE users per week the product and support can absorb
  --capacity-on   active (default) or joins. Use joins when every person who
                  joins uses the scarce thing, active or not (a tutor slot,
                  an onboarding call, a shipped device)
  --invite-join   share of invited list members who join (0.55 or 55%)
  --join-active   share of joiners who become active (0.60 or 60%)
  --pass-along    invites each joined user can pass to someone else (default 0)
  --pass-accept   share of pass-along invites that are accepted (default 0)
  --list-growth   new people joining the list per week while gated (default 0)
  --start         date of the first batch, YYYY-MM-DD
  --max-weeks     how far to plan (default 26)

Rates are fractions (0.55) or percentages with the sign (55%). A bare 55 is
refused, because it is ambiguous. The two main rates can also be given as
counts from a pilot (228/400); the plan then shows what the pilot's own
uncertainty does to it.

CODES
-----
Read one row per invite code:

    code,venue,cap,released_at,exhausted_at,redeemed,activated
    fw200,Fieldwork forum,200,2026-03-10 09:30,2026-03-10 12:05,200,118

    python release_plan.py codes codes.csv

exhausted_at may be blank (the code never ran out). Times are YYYY-MM-DD HH:MM
in one time zone. Codes are ranked by activated users, not by volume.
"""
import argparse
import csv
import datetime as dt
import math
import sys

MIN_N = 30          # smallest group whose rate is read at all
ALPHA = 0.05        # family-wise level for the code comparison (Bonferroni)
Z95 = 1.959964

CODE_VERDICTS = ("higher activation than the rest", "lower activation than the rest",
                 "no clear difference", "too small to read")


def fail(msg):
    sys.stderr.write(msg.rstrip() + "\n")
    sys.exit(2)


def _plain_error(self, message):
    # argparse would print a usage block; one sentence is enough.
    msg = str(message).strip()
    msg = msg[:1].upper() + msg[1:]
    if not msg.endswith("."):
        msg += "."
    fail(msg + " Run with --help to see the options.")


argparse.ArgumentParser.error = _plain_error


# ---------------------------------------------------------------- parsing

def parse_number(text, name, lo=0.0, integer=False, allow_zero=True, where=""):
    s = (text or "").strip()
    pre = f"{where}{name}"
    if s == "":
        fail(f"{pre} is blank; a number is needed.")
    if "," in s:
        fail(f"{pre} is '{s}'. Commas are not accepted: write decimals with a full stop and no thousands "
             "separators (1500, 1.5).")
    try:
        x = float(s)
    except ValueError:
        fail(f"{pre} is '{s}', which is not a number.")
    if math.isnan(x) or math.isinf(x):
        fail(f"{pre} is '{s}'; it must be a finite number.")
    if x < lo:
        fail(f"{pre} is {s}; it cannot be below {lo:g}.")
    if not allow_zero and x == 0:
        fail(f"{pre} is 0; it must be greater than zero.")
    if integer and x != int(x):
        fail(f"{pre} is {s}; it must be a whole number.")
    return x


def parse_rate(text, name, allow_zero=False):
    s = (text or "").strip()
    if s.endswith("%"):
        x = parse_number(s[:-1], name) / 100.0
        if 0 < x < 0.01:
            v = x * 100
            fail(f"{name} is {s}, under 1 in 100, which looks like a typo. If you meant {v * 100:g} in 100, write "
                 f"{v * 100:g}% or {v:g}; if you do mean {s}, write it as the fraction {x:g}.")
    else:
        x = parse_number(s, name)
        if x > 1:
            fail(f"{name} is {s}, outside 0 to 1. Give a fraction (0.35) or a percentage with the sign (35%).")
    if x > 1:
        fail(f"{name} is {s}; a rate cannot exceed 100%.")
    if x == 0 and not allow_zero:
        fail(f"{name} is 0. Nobody would get through that step, so no plan is possible.")
    return x


def parse_rate_or_counts(text, name):
    """A rate (0.55, 55%) or pilot counts (228/400). Returns (rate, k, n); k and n are None for a bare rate."""
    s = (text or "").strip()
    if "/" not in s:
        return parse_rate(s, name), None, None
    parts = s.split("/")
    if len(parts) != 2:
        fail(f"{name} is '{s}'. Give a rate (0.55 or 55%) or counts such as 228/400.")
    k = parse_number(parts[0], name, integer=True)
    n = parse_number(parts[1], name, integer=True, allow_zero=False)
    if k > n:
        fail(f"{name} is '{s}': the first count cannot be larger than the second.")
    if k == 0:
        fail(f"{name} is '{s}'. Nobody got through that step, so no plan is possible.")
    return k / n, int(k), int(n)


def parse_date(s, name):
    try:
        return dt.datetime.strptime(s.strip(), "%Y-%m-%d").date()
    except ValueError:
        fail(f"{name} is '{s}'; expected a date such as 2027-01-11.")


TS_FORMATS = ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%dT%H:%M:%S", "%Y-%m-%d")


def parse_ts(s, name, where):
    for f in TS_FORMATS:
        try:
            return dt.datetime.strptime(s.strip(), f)
        except ValueError:
            pass
    fail(f"{where}{name} is '{s}'; expected a date and time such as 2026-03-11 10:02.")


def load_csv(path, required):
    try:
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        fail(f"Cannot read {path}: {e.strerror or e}.")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        fail(f"{path} is not UTF-8 text. Save it as a UTF-8 CSV (in a spreadsheet: CSV UTF-8).")
    if not text.strip():
        fail(f"{path} is empty. Expected a header row with: {', '.join(required)}.")
    lines = text.splitlines()
    head = lines[0]
    if ";" in head and "," not in head:
        fail(f"{path} is separated by semicolons. Save it as a comma-separated CSV.")
    if "\t" in head and "," not in head:
        fail(f"{path} is separated by tabs. Save it as a comma-separated CSV.")
    reader = csv.reader(lines)
    header = [(c or "").strip().lower() for c in next(reader)]
    missing = [c for c in required if c not in header]
    if missing:
        fail(f"{path} is missing column {', '.join(missing)}. Found: {', '.join(header)}.")
    dup = sorted({c for c in header if header.count(c) > 1 and c})
    if dup:
        fail(f"{path} has the column {', '.join(dup)} more than once.")
    rows = []
    for ln, cells in enumerate(reader, 2):
        if not any((c or "").strip() for c in cells):
            continue
        if len(cells) != len(header):
            fail(f"Line {ln} of {path} has {len(cells)} cells; the header has {len(header)}. "
                 "Check for a missing value or an unquoted comma.")
        row = {h: (c or "").strip() for h, c in zip(header, cells)}
        row["_line"] = ln
        rows.append(row)
    if not rows:
        fail(f"{path} has a header but no data rows.")
    return rows


# ---------------------------------------------------------------- statistics

def wilson(k, n, z=Z95):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def two_prop_p(k1, n1, k2, n2):
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2)) if 0 < p < 1 else 0
    if se == 0:
        return 1.0
    z = (k1 / n1 - k2 / n2) / se
    return math.erfc(abs(z) / math.sqrt(2))


def fmt_p(p):
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def pct(x, digits=0):
    return f"{100 * x:.{digits}f}%"


# ---------------------------------------------------------------- plan

CAP_ON_JOINS = False   # set by cmd_plan: does every joiner use capacity, or only those who become active?


def simulate(L0, C, r1, r2, k, r3, g, weeks):
    """Return list of week dicts and the exhaustion week (or None)."""
    c2 = 1.0 if CAP_ON_JOINS else r2    # capacity used per person who joins
    L = L0
    prev_joins = 0.0
    out = []
    exhausted = None
    throttle_week = None
    for w in range(1, weeks + 1):
        start_list = L
        pass_joins = prev_joins * k * r3
        throttled = False
        if pass_joins * c2 > C:
            pass_joins = C / c2
            throttled = True
            if throttle_week is None:
                throttle_week = w
        room = C - pass_joins * c2
        need = room / (r1 * c2)
        invites = min(L, need)
        if exhausted is None and L > 0 and need >= L:
            exhausted = w
        list_joins = invites * r1
        joins = list_joins + pass_joins
        active = joins * r2
        L = L - invites + g
        prev_joins = joins
        out.append(dict(week=w, list_start=start_list, invites=invites, list_joins=list_joins,
                        pass_joins=pass_joins, active=active, list_end=L, used=joins * c2 / C,
                        throttled=throttled))
    return out, exhausted, throttle_week


def exhaust_label(e, weeks):
    return f"week {e}" if e else f"not within {weeks} weeks"


def cmd_plan(a):
    L0 = parse_number(a.waitlist, "--waitlist", integer=True)
    C = parse_number(a.capacity, "--capacity", allow_zero=False)
    global CAP_ON_JOINS
    CAP_ON_JOINS = a.capacity_on == "joins"
    unit = "new joiners" if CAP_ON_JOINS else "new active users"
    r1, k1, n1p = parse_rate_or_counts(a.invite_join, "--invite-join")
    r2, k2, n2p = parse_rate_or_counts(a.join_active, "--join-active")
    k = parse_number(a.pass_along, "--pass-along")
    r3 = parse_rate(a.pass_accept, "--pass-accept", allow_zero=True)
    g = parse_number(a.list_growth, "--list-growth")
    start = parse_date(a.start, "--start")
    W = int(parse_number(a.max_weeks, "--max-weeks", lo=1, integer=True))
    if W > 260:
        fail("--max-weeks is above 260 (five years). Plan a shorter horizon.")
    if k > 0 and r3 == 0:
        fail("--pass-along is set but --pass-accept is 0. Give the acceptance rate, or drop --pass-along.")

    weeks, ex, thr = simulate(L0, C, r1, r2, k, r3, g, W)

    print("# Gated release plan\n")
    print(f"- List now: {L0:,.0f}. Capacity: {C:,.0f} {unit} per week"
          + (" (every joiner uses capacity, active or not)." if CAP_ON_JOINS else "."))

    def src(kk, nn):
        if nn is None:
            return " (assumed)"
        if nn < MIN_N:
            return f" ({kk} of {nn}: too small to read, treat as an assumption)"
        lo_, hi_ = wilson(kk, nn)
        return f" ({kk} of {nn}; 95% interval {pct(lo_)} to {pct(hi_)})"
    per = (f"{1 / r1:.2f} invites per joiner" if CAP_ON_JOINS else f"{1 / (r1 * r2):.2f} invites per new active user")
    print(f"- Invite to join: {pct(r1)}{src(k1, n1p)}. Join to active: {pct(r2)}{src(k2, n2p)}. So {per} "
          "from the list.")
    if k > 0:
        print(f"- Pass-along: {k:g} invites per joined user, {pct(r3)} accepted, arriving the week after. "
              f"Each joined user brings {k * r3:.2f} more joined users.")
    print(f"- List growth while gated: {g:,.0f} per week. First batch {start.isoformat()}.\n")
    print("All counts are expected values from the rates above, rounded. They are a plan, not a forecast: "
          "re-run with measured rates after each batch.\n")

    print("## Batch schedule\n")
    print("| Week | Batch date | List at start | Invite from list | Joins from list | Joins by pass-along | "
          "New active | Capacity used | List at end |")
    print("|---|---|---|---|---|---|---|---|---|")
    for wk in weeks:
        d = start + dt.timedelta(days=7 * (wk["week"] - 1))
        flag = " (pass-along capped)" if wk["throttled"] else ""
        print(f"| {wk['week']} | {d.isoformat()} | {wk['list_start']:,.0f} | {wk['invites']:,.0f} | "
              f"{wk['list_joins']:,.0f} | {wk['pass_joins']:,.0f}{flag} | {wk['active']:,.0f} | "
              f"{pct(wk['used'])} | {wk['list_end']:,.0f} |")

    print("\n## When the list runs out\n")
    if L0 == 0:
        print("The list is empty, so there is nothing to release. Every admission comes from list growth and "
              "pass-along.")
    elif ex:
        d = start + dt.timedelta(days=7 * (ex - 1))
        print(f"**The list as it stands is exhausted in week {ex} (batch of {d.isoformat()}).** From then on "
              "the list no longer limits admissions: capacity does. That is the earliest point to consider "
              "opening fully; the conditions in the skill still apply.")
        if g > 0:
            print(f"\nAfter that week each batch is only the {g:,.0f} people who joined the list that week.")
    else:
        last = weeks[-1]
        tail = weeks[-4:] if len(weeks) >= 4 else weeks
        drift = (tail[-1]["list_end"] - tail[0]["list_start"]) / len(tail)
        if tail[-1]["invites"] < 0.5 and all(w_["throttled"] for w_ in tail):
            moving = (f"The list ends at {last['list_end']:,.0f} and grows by about {drift:,.0f} a week"
                      if drift > 0.5 else f"The list is stuck at {last['list_end']:,.0f}")
            print(f"**Never at this capacity.** {moving}: pass-along users take all of the capacity, so nobody is "
                  "invited from the list.")
        elif drift < -0.5:
            more = last["list_end"] / -drift
            print(f"**Not exhausted within {W} weeks.** The list ends at {last['list_end']:,.0f} and is shrinking "
                  f"by about {-drift:,.0f} a week, so at this pace it runs out about {more:,.0f} weeks later.")
        else:
            print(f"**Never at this capacity.** The list ends at {last['list_end']:,.0f} and grows by about "
                  f"{drift:,.0f} a week: people join faster than capacity lets you admit them.")
        lo, hi = C, C * 64
        if k * r3 >= 1:
            print("\nMore capacity is not the fix here. While each joined user brings one or more others, "
                  "pass-along fills whatever capacity there is. Cut pass-along invites first (see the warning "
                  "below), then re-run.")
        elif simulate(L0, hi, r1, r2, k, r3, g, W)[1] is None:
            print(f"\nEven {hi:,.0f} {unit} a week would not clear it within {W} weeks.")
        else:
            for _ in range(40):
                mid = (lo + hi) / 2
                if simulate(L0, mid, r1, r2, k, r3, g, W)[1] is None:
                    lo = mid
                else:
                    hi = mid
            print(f"\nTo clear the list within {W} weeks you would need capacity of about {math.ceil(hi):,} "
                  f"{unit} a week.")

    if k * r3 >= 1:
        print("\n## Pass-along warning\n")
        print(f"Each joined user brings {k * r3:.2f} more. At 1 or above the pass-along chain grows every week on "
              "its own" + (f" and fills capacity from week {thr}" if thr else "") + ", leaving no room for the "
              f"list. Keep invites per user below {1 / r3:.1f} (under one accepted invite per joined user), lower "
              "still if the list must keep moving, or pause pass-along invites whenever capacity is full.")
    elif thr:
        print(f"\nIn week {thr} pass-along joins alone would exceed capacity; they are capped in the table. "
              "Pause pass-along invites that week or raise capacity.")

    print("\n## Sensitivity to the two rates\n")
    print("Week the current list is exhausted, with each rate scaled. Rows: invite to join. Columns: join to "
          "active.\n")
    mult = (0.5, 0.75, 1.0, 1.25, 1.5)
    r2s = sorted({min(1.0, r2 * m) for m in mult})
    r1s = sorted({min(1.0, r1 * m) for m in mult})
    print("| Invite to join (rows) / join to active (columns) | " + " | ".join(pct(x) for x in r2s) + " |")
    print("|---|" + "---|" * len(r2s))
    any_ex = False
    for x in r1s:
        cells = []
        for y in r2s:
            e = simulate(L0, C, x, y, k, r3, g, W)[1]
            any_ex = any_ex or bool(e)
            mark = "**" if (x == r1 and y == r2) else ""
            cells.append(f"{mark}{exhaust_label(e, W)}{mark}")
        print(f"| {pct(x)} | " + " | ".join(cells) + " |")
    if any_ex:
        print("\nLower rates exhaust the list sooner: more invites are needed to fill the same capacity. "
              "Higher rates make it last longer and leave the gate in place for more weeks.")
    else:
        print(f"\nNo combination in this grid runs the list out within {W} weeks: the list grows faster than "
              "capacity can drain it at any of these rates.")
    if CAP_ON_JOINS:
        print("\nWith capacity counted on joins, join to active changes how many active users you end up with, "
              "not the schedule, so the columns match.")

    def ew(x, y):
        e = simulate(L0, C, x, y, k, r3, g, W)[1]
        return e if e else W + 1
    base = ew(r1, r2)
    s1 = max(abs(ew(r1 * 0.75, r2) - base), abs(ew(min(1.0, r1 * 1.25), r2) - base))
    s2 = max(abs(ew(r1, r2 * 0.75) - base), abs(ew(r1, min(1.0, r2 * 1.25)) - base))
    if s1 == 0 and s2 == 0:
        print("\nMoving either rate by a quarter does not change the exhaustion week.")
    else:
        if s1 == s2:
            print(f"\nThe plan is equally sensitive to **both rates**: moving either by a quarter shifts the "
                  f"exhaustion week by up to {s1} week(s). Measure both in the first batch.")
        else:
            name = "invite to join" if s1 > s2 else "join to active"
            print(f"\nThe plan is most sensitive to **{name}**: moving it by a quarter shifts the exhaustion "
                  f"week by up to {max(s1, s2)} week(s), against {min(s1, s2)} for the other rate. Measure it "
                  "first.")

    if (n1p and n1p >= MIN_N) or (n2p and n2p >= MIN_N):
        a1 = wilson(k1, n1p) if (n1p and n1p >= MIN_N) else (r1, r1)
        a2 = wilson(k2, n2p) if (n2p and n2p >= MIN_N) else (r2, r2)
        e_lo = simulate(L0, C, a1[0], a2[0], k, r3, g, W)[1]
        e_hi = simulate(L0, C, a1[1], a2[1], k, r3, g, W)[1]
        first_lo = simulate(L0, C, a1[0], a2[0], k, r3, g, 1)[0][0]["invites"]
        first_hi = simulate(L0, C, a1[1], a2[1], k, r3, g, 1)[0][0]["invites"]
        print("\n## What the pilot's sample size does to the plan\n")
        def when(e):
            return f"runs out in week {e}" if e else f"does not run out within {W} weeks"
        print(f"The rates come from a pilot, so they carry its uncertainty. With both rates at the low end of their "
              f"95% intervals the first batch is {first_lo:,.0f} invites and the list {when(e_lo)}; at the high "
              f"end, {first_hi:,.0f} invites and the list {when(e_hi)}. "
              f"**Send {first_hi:,.0f} in week 1, not the {weeks[0]['invites']:,.0f} in the schedule**, which is "
              "sized on the pilot's point estimates: if the rates turn out lower you have spare capacity, which is "
              "cheaper than too many people arriving at once. Then re-run with the first batch's measured rates.")

    n1 = weeks[0]["invites"] if weeks else 0
    print("\n## Re-measure after the first batch\n")
    if n1 < MIN_N:
        print(f"The first batch is {n1:,.0f} invites. Too small to read: a rate from fewer than {MIN_N} people "
              "says little. Treat the first few batches together as one measurement.")
    else:
        lo_, hi_ = wilson(round(n1 * r1), round(n1))
        j1 = n1 * r1
        print(f"The first batch of {n1:,.0f} invites will measure invite to join to within about "
              f"{pct(lo_)} to {pct(hi_)} (95% interval if the true rate is {pct(r1)}).")
        if j1 >= MIN_N:
            lo2, hi2 = wilson(round(j1 * r2), round(j1))
            print(f"Its {j1:,.0f} joiners measure join to active to within about {pct(lo2)} to {pct(hi2)}.")
        else:
            print(f"Its {j1:,.0f} joiners are too small to read join to active (need {MIN_N}); pool the first "
                  "batches before trusting that rate.")
        print("Re-run this plan with the measured rates before sizing the second batch.")

    print("\n## What this does not show\n")
    print("- The rates are your assumptions. Later batches come from further down the list and often join "
          "and activate at lower rates than the first.")
    print("- Pass-along invitees are assumed to be people outside the list. If many are already on it, the list "
          "runs out sooner than shown.")
    print("- Capacity is taken as fixed. If reliability or support load improves, re-run with the new figure.")
    if CAP_ON_JOINS:
        print("- Capacity here is new joiners per week. People admitted in earlier weeks who keep using the same "
              "scarce resource (a weekly tutor slot, ongoing support) are not counted; subtract their ongoing load "
              "from capacity before you enter it.")
    else:
        print("- Capacity is counted in new active users. Joiners who never become active are assumed to cost "
              "nothing. If each joiner uses the scarce resource once (a first session, an onboarding call), re-run "
              "with --capacity-on joins.")
    print("- Nothing here says whether the product is ready to open. That is a reliability and retention "
          "judgement, not a list-size one.")


# ---------------------------------------------------------------- codes

def fmt_dur(td):
    mins = td.total_seconds() / 60
    if mins < 90:
        return f"{mins:.0f} min"
    if mins < 48 * 60:
        return f"{mins / 60:.1f} h"
    return f"{mins / 1440:.1f} days"


def cmd_codes(a):
    req = ["code", "venue", "cap", "released_at", "exhausted_at", "redeemed", "activated"]
    rows = load_csv(a.csv, req)
    seen = {}
    data, notes = [], []
    for r in rows:
        w = f"Line {r['_line']}: "
        code = r["code"]
        if not code:
            fail(f"{w}code is blank.")
        if code.lower() in seen:
            fail(f"{w}code '{code}' already appears on line {seen[code.lower()]}. Each code needs one row.")
        seen[code.lower()] = r["_line"]
        cap = parse_number(r["cap"], "cap", integer=True, allow_zero=False, where=w)
        red = parse_number(r["redeemed"], "redeemed", integer=True, where=w)
        act = parse_number(r["activated"], "activated", integer=True, where=w)
        if act > red:
            fail(f"{w}activated ({act:.0f}) is more than redeemed ({red:.0f}). Activated users must be a subset "
                 "of those who redeemed.")
        if not r["released_at"]:
            fail(f"{w}released_at is blank.")
        rel = parse_ts(r["released_at"], "released_at", w)
        exh = parse_ts(r["exhausted_at"], "exhausted_at", w) if r["exhausted_at"] else None
        if exh is not None and exh < rel:
            fail(f"{w}exhausted_at ({r['exhausted_at']}) is before released_at ({r['released_at']}).")
        if red > cap:
            notes.append(f"{code}: redeemed ({red:.0f}) is above the cap ({cap:.0f}); the cap was not enforced.")
        if exh is not None and red < cap:
            notes.append(f"{code}: marked exhausted with {red:.0f} of {cap:.0f} redeemed; time to exhaust is "
                         "read as the time it was closed.")
        data.append(dict(code=code, venue=r["venue"] or "?", cap=cap, red=red, act=act, rel=rel, exh=exh))

    tot_red = sum(d["red"] for d in data)
    tot_act = sum(d["act"] for d in data)
    testable = [d for d in data if d["red"] >= MIN_N]
    m = len(testable)
    for d in data:
        if d["red"] < MIN_N:
            d["verdict"] = CODE_VERDICTS[3]
            d["p"] = None
            continue
        ork, orn = tot_act - d["act"], tot_red - d["red"]
        if orn < MIN_N or len(data) < 2:
            d["verdict"] = CODE_VERDICTS[2]
            d["p"] = None
            continue
        p = min(1.0, two_prop_p(d["act"], d["red"], ork, orn) * max(1, m))
        d["p"] = p
        if p < ALPHA:
            d["verdict"] = CODE_VERDICTS[0] if d["act"] / d["red"] > ork / orn else CODE_VERDICTS[1]
        else:
            d["verdict"] = CODE_VERDICTS[2]

    data.sort(key=lambda d: (-d["act"], -d["red"], d["code"]))
    by_vol = sorted(data, key=lambda d: (-d["red"], d["code"]))
    vol_rank = {d["code"]: i + 1 for i, d in enumerate(by_vol)}

    print("# Invite code read-out\n")
    print(f"{len(data)} codes, {tot_red:,.0f} redeemed, {tot_act:,.0f} activated"
          + (f" ({pct(tot_act / tot_red)} overall)" if tot_red else "") + ".\n")
    print("Ranked by activated users. Activation is read only for codes with at least "
          f"{MIN_N} redemptions. Each code is compared with all other codes pooled; p-values are "
          f"Bonferroni-adjusted for the {m} codes compared, at a family-wise level of {ALPHA:g}.\n")
    print("| Rank | Code | Venue | Cap | Redeemed | Redemption rate | Time to exhaust | Activated | "
          "Activation rate (95% interval) | Activated per 100 invites | Adjusted p | Verdict | Rank by volume |")
    print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for i, d in enumerate(data, 1):
        rr = d["red"] / d["cap"]
        tte = fmt_dur(d["exh"] - d["rel"]) if d["exh"] else f"not exhausted ({pct(min(rr, 9.99))} used)"
        if d["red"] >= MIN_N:
            lo, hi = wilson(d["act"], d["red"])
            ar = f"{pct(d['act'] / d['red'])} ({pct(lo)} to {pct(hi)})"
        else:
            ar = f"Too small to read ({d['red']:.0f} redeemed; need {MIN_N})"
        pp = fmt_p(d["p"]) if d["p"] is not None else "n/a"
        print(f"| {i} | {d['code']} | {d['venue']} | {d['cap']:,.0f} | {d['red']:,.0f} | {pct(rr)} | {tte} | "
              f"{d['act']:,.0f} | {ar} | {100 * d['act'] / d['cap']:.0f} | {pp} | {d['verdict']} | "
              f"{vol_rank[d['code']]} |")

    venues = {}
    for d in data:
        venues.setdefault(d["venue"], []).append(d)
    if any(len(v) > 1 for v in venues.values()):
        print("\n## By venue\n")
        print("| Venue | Codes | Cap | Redeemed | Activated | Activation rate (95% interval) |")
        print("|---|---|---|---|---|---|")
        for v, ds in sorted(venues.items(), key=lambda kv: -sum(d["act"] for d in kv[1])):
            c, r_, k_ = sum(d["cap"] for d in ds), sum(d["red"] for d in ds), sum(d["act"] for d in ds)
            if r_ >= MIN_N:
                lo, hi = wilson(k_, r_)
                ar = f"{pct(k_ / r_)} ({pct(lo)} to {pct(hi)})"
            else:
                ar = "Too small to read"
            print(f"| {v} | {len(ds)} | {c:,.0f} | {r_:,.0f} | {k_:,.0f} | {ar} |")

    print("\n## Reading\n")
    hi_ = [d["code"] for d in data if d["verdict"] == CODE_VERDICTS[0]]
    lo_ = [d["code"] for d in data if d["verdict"] == CODE_VERDICTS[1]]
    small = [d["code"] for d in data if d["verdict"] == CODE_VERDICTS[3]]
    if hi_:
        print(f"- Higher activation than the rest: {', '.join(hi_)}. These venues send users who stay; give them "
              "the next allocations.")
    if lo_:
        print(f"- Lower activation than the rest: {', '.join(lo_)}. Volume from these venues overstates their "
              "value.")
    if not hi_ and not lo_:
        print("- No code's activation rate is distinguishable from the others. Rank venues by activated users "
              "and do not read quality differences into the rates.")
    if small:
        print(f"- Too small to read: {', '.join(small)}. Each needs at least {MIN_N} redemptions before its "
              "activation rate means anything.")
    fast = [d for d in data if d["exh"]]
    if fast:
        f0 = min(fast, key=lambda d: (d["exh"] - d["rel"]) / d["cap"])
        print(f"- Fastest per invite: {f0['code']} ran out in {fmt_dur(f0['exh'] - f0['rel'])} for "
              f"{f0['cap']:,.0f} invites. Speed shows demand at release time; activation shows whether it "
              "lasted.")
    if notes:
        print("\n## Data notes\n")
        for n in notes:
            print(f"- {n}")

    print("\n## What this does not show\n")
    print("- A code counts only the people who used it. Anyone who arrived from the same venue without the code "
          "is in nobody's column, so venue totals are a floor.")
    print("- Time to exhaust depends on the hour and day of release and on the cap. Compare codes released "
          "under similar conditions.")
    print("- Differences in activation are associations. Venues differ in who reads them and in when their "
          "users were admitted; a later batch also meets a more mature product.")
    print("- Activation is only as good as its definition and the time allowed for it. Use the same window "
          "for every code.")


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(description="Plan a gated beta's batch releases (plan) or read invite codes "
                                            "afterwards (codes). Output is Markdown.",
                                formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = p.add_subparsers(dest="cmd")
    pl = sub.add_parser("plan", help="week-by-week batch schedule")
    pl.add_argument("--waitlist", required=True, help="people on the list now")
    pl.add_argument("--capacity", required=True, help="new active users per week the product can absorb")
    pl.add_argument("--capacity-on", choices=("active", "joins"), default="active",
                    help="what uses capacity: users who become active (default) or everyone who joins")
    pl.add_argument("--invite-join", required=True,
                    help="share of invited list members who join (0.55, 55%%, or pilot counts 228/400)")
    pl.add_argument("--join-active", required=True,
                    help="share of joiners who become active (0.60, 60%%, or pilot counts 121/228)")
    pl.add_argument("--pass-along", default="0", help="invites each joined user can pass on (default 0)")
    pl.add_argument("--pass-accept", default="0", help="share of pass-along invites accepted (default 0)")
    pl.add_argument("--list-growth", default="0", help="new list sign-ups per week while gated (default 0)")
    pl.add_argument("--start", required=True, help="date of the first batch, YYYY-MM-DD")
    pl.add_argument("--max-weeks", default="26", help="weeks to plan (default 26, at most 260)")
    co = sub.add_parser("codes", help="read invite codes: redemption, time to exhaust, activation")
    co.add_argument("csv", help="CSV with code,venue,cap,released_at,exhausted_at,redeemed,activated")
    a = p.parse_args()
    if a.cmd == "plan":
        cmd_plan(a)
    elif a.cmd == "codes":
        cmd_codes(a)
    else:
        fail("Choose a mode: plan (week-by-week batch schedule) or codes (read invite codes). "
             "Run with --help to see the options.")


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
