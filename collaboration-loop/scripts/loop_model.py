#!/usr/bin/env python3
"""Model a collaboration loop: users sharing real work with people who are not
users yet, with no reward, and compare it with a referral loop.

Standard library only (Python 3.8+). Output is Markdown on stdout.

Two ways to give the loop's rates.

1. From a share log (preferred). One CSV row per recipient of a share:

    share_id,sharer_id,sharer_signup_date,share_date,recipient_id,
    recipient_is_user,opened,signed_up,signup_date,activated

  recipient_is_user, opened, signed_up, activated   yes or no
  signup_date   the recipient's sign-up date (blank unless signed_up is yes)
  dates         YYYY-MM-DD

    python loop_model.py --events assets/example_shares.csv --active-users 600 --churn 0.04

  --active-users is the average number of active users over the dates the log
  covers. Shares per active user per period are computed from it.

2. From rates you already have:

    python loop_model.py --active-users 600 --shares-per-user 0.3 \
        --recipients-per-share 2.4 --non-user-share 0.35 --open-rate 0.6 \
        --signup-rate 0.25 --activation-rate 0.55 --days-to-first-share 9 \
        --days-share-to-signup 2 --shares-observed 540 --churn 0.04

  Rates are fractions (0.35) or percentages with the sign ("35%").
  --shares-observed is how many share actions the rates were measured on.
  Without it the rates are treated as assumptions and no interval is given.

Optional referral loop for a side-by-side comparison (all four needed):
  --ref-invites-per-user  invites sent per active user per period
  --ref-signup-rate       invite to sign-up
  --ref-activation-rate   sign-up to activation
  --ref-cycle-days        days from a user's sign-up to their invitee's sign-up
  --ref-invites-observed  invites the rates were measured on (optional)
  --ref-cost              reward cost per completed referral (optional)

Verdicts, from a fixed list:
  too small to read, loop compounds on its own, loop adds users but does not
  compound, cannot tell yet, compounding not judged (no churn given)
"""
import argparse
import csv
import datetime as dt
import math
import statistics as st
import sys

VERDICTS = ["too small to read", "loop compounds on its own", "loop adds users but does not compound",
            "no loop measured",
            "cannot tell yet", "compounding not judged (no churn given)"]
MIN_ACTIVATED = 20      # activated sign-ups needed before the loop rate is read
Z90 = 1.6449            # 90% two-sided
EV_COLS = ["share_id", "sharer_id", "sharer_signup_date", "share_date", "recipient_id",
           "recipient_is_user", "opened", "signed_up", "signup_date", "activated"]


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


# ---------------------------------------------------------------- parsing

def rate_arg(s):
    v = s.strip()
    pct = v.endswith("%")
    core = v[:-1].strip() if pct else v
    if "," in core:
        raise argparse.ArgumentTypeError(f"'{s}' uses a comma; use a decimal point (0.35 or 35%).")
    try:
        x = float(core)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{s}' is not a number.")
    if not math.isfinite(x):
        raise argparse.ArgumentTypeError(f"'{s}' is not a finite number.")
    if pct:
        x /= 100
    if x < 0 or x > 1:
        raise argparse.ArgumentTypeError(f"'{s}' is outside 0 to 1. Give a fraction (0.35) or a percentage with the "
                                         "sign (35%); a bare 35 is refused.")
    return x


def nonneg_arg(s):
    if "," in s:
        raise argparse.ArgumentTypeError(f"'{s}' uses a comma; write 1.5 or 1500.")
    try:
        x = float(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{s}' is not a number.")
    if not math.isfinite(x) or x < 0:
        raise argparse.ArgumentTypeError(f"'{s}' must be a finite number, zero or more.")
    return x


def pos_int_arg(s):
    try:
        x = int(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{s}' must be a whole number.")
    if x <= 0:
        raise argparse.ArgumentTypeError(f"'{s}' must be above zero.")
    return x


def parse_date(v, col, row):
    try:
        return dt.date.fromisoformat(v)
    except ValueError:
        die(f"Row {row}: {col} is '{v}', expected a date as YYYY-MM-DD.")


def yesno(v, col, row):
    x = v.strip().lower()
    if x not in ("yes", "no"):
        die(f"Row {row}: {col} is '{v}'. Allowed values: yes, no.")
    return x == "yes"


def load_events(path):
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError as e:
        die(f"Cannot read {path}: {e.strerror or e}.")
    with f:
        text = f.read()
    if not text.strip():
        die(f"{path} is empty. Expected a header row with: {', '.join(EV_COLS)}.")
    rows = [r for r in csv.reader(text.splitlines()) if any(c.strip() for c in r)]
    header = [c.strip().lower() for c in rows[0]]
    if len(header) == 1 and (";" in header[0] or "\t" in header[0]):
        die(f"{path} looks semicolon- or tab-separated (the header is one column). Save it as a comma-separated CSV.")
    missing = [c for c in EV_COLS if c not in header]
    if missing:
        die(f"{path} is missing column(s): {', '.join(missing)}.")
    if len(rows) == 1:
        die(f"{path} has a header but no data rows.")
    idx = {c: header.index(c) for c in EV_COLS}
    shares, seen = {}, set()
    recs = []
    for i, r in enumerate(rows[1:], 2):
        if len(r) != len(header):
            die(f"Row {i} of {path} has {len(r)} cells; the header has {len(header)}.")
        g = {c: r[idx[c]].strip() for c in EV_COLS}
        for c in ("share_id", "sharer_id", "recipient_id"):
            if not g[c]:
                die(f"Row {i}: {c} is blank.")
        key = (g["share_id"], g["recipient_id"])
        if key in seen:
            die(f"Row {i}: recipient {g['recipient_id']} appears twice in share {g['share_id']}. Each row must be one recipient of one share.")
        seen.add(key)
        su = parse_date(g["sharer_signup_date"], "sharer_signup_date", i)
        sd = parse_date(g["share_date"], "share_date", i)
        if sd < su:
            die(f"Row {i}: share_date {sd} is before the sharer's sign-up date {su}.")
        is_user = yesno(g["recipient_is_user"], "recipient_is_user", i)
        opened = yesno(g["opened"], "opened", i)
        signed = yesno(g["signed_up"], "signed_up", i)
        act = yesno(g["activated"], "activated", i)
        if is_user and signed:
            die(f"Row {i}: the recipient was already a user, so signed_up must be no.")
        if signed and not opened:
            die(f"Row {i}: signed_up is yes but opened is no. A recipient must open the share to sign up through it.")
        if act and not signed:
            die(f"Row {i}: activated is yes but signed_up is no.")
        rd = None
        if signed:
            if not g["signup_date"]:
                die(f"Row {i}: signed_up is yes but signup_date is blank.")
            rd = parse_date(g["signup_date"], "signup_date", i)
            if rd < sd:
                die(f"Row {i}: signup_date {rd} is before share_date {sd}.")
        elif g["signup_date"]:
            die(f"Row {i}: signup_date is filled in but signed_up is no.")
        prev = shares.get(g["share_id"])
        if prev and (prev[0] != g["sharer_id"] or prev[1] != sd):
            die(f"Row {i}: share {g['share_id']} has a different sharer or date from its earlier rows.")
        shares[g["share_id"]] = (g["sharer_id"], sd, su)
        recs.append(dict(share=g["share_id"], sharer=g["sharer_id"], su=su, sd=sd, user=is_user,
                         opened=opened, signed=signed, rd=rd, act=act))
    return recs, shares


def rates_from_events(recs, shares, active_users, period_days):
    n_shares = len(shares)
    days = [s[1] for s in shares.values()]
    start, end = min(days), max(days)
    span = (end - start).days + 1
    n_rec = len(recs)
    nonusers = [r for r in recs if not r["user"]]
    opened = [r for r in nonusers if r["opened"]]
    signed = [r for r in opened if r["signed"]]
    act = [r for r in signed if r["act"]]
    first_share = {}
    for sid, (sharer, sd, su) in shares.items():
        if sharer not in first_share or sd < first_share[sharer][0]:
            first_share[sharer] = (sd, su)
    in_window = [(sd - su).days for sd, su in first_share.values() if su >= start]
    d1_basis = "sharers who signed up inside the log's dates"
    if len(in_window) < 10:
        in_window = [(sd - su).days for sd, su in first_share.values()]
        d1_basis = "all sharers (fewer than 10 joined inside the log's dates, so this overstates the delay)"
    d2 = [(r["rd"] - r["sd"]).days for r in signed]
    # distinct sharers in each period-length stretch of the log (whole stretches only, unless the log is shorter)
    per_window = {}
    for sharer, sd, _su in shares.values():
        per_window.setdefault((sd - start).days // period_days, set()).add(sharer)
    full = [len(v) for w, v in per_window.items() if (w + 1) * period_days <= span] or [len(first_share)]
    sharers_per_period = sum(full) / len(full)
    m = dict(
        shares_per_user=n_shares / active_users / (span / period_days),
        recipients_per_share=n_rec / n_shares,
        non_user_share=len(nonusers) / n_rec if n_rec else 0.0,
        open_rate=len(opened) / len(nonusers) if nonusers else 0.0,
        signup_rate=len(signed) / len(opened) if opened else 0.0,
        activation_rate=len(act) / len(signed) if signed else 0.0,
        days_to_first_share=st.median(in_window) if in_window else 0.0,
        days_share_to_signup=st.median(d2) if d2 else 0.0,
        counts=dict(shares=n_shares, recipients=n_rec, nonusers=len(nonusers), opened=len(opened),
                    signed=len(signed), activated=len(act)),
        span=(start, end, span), d1_basis=d1_basis, n_sharers=len(first_share),
        sharers_per_period=sharers_per_period,
    )
    if span < period_days:
        m["short_span"] = True
    return m


# ---------------------------------------------------------------- statistics

def wilson(k, n, z=Z90):
    if n == 0:
        return 0.0, 1.0
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def loop_k(m):
    return (m["shares_per_user"] * m["recipients_per_share"] * m["non_user_share"] * m["open_rate"]
            * m["signup_rate"] * m["activation_rate"])


RATE_KEYS = [("non_user_share", "share of recipients who are not users", "recipients", "nonusers"),
             ("open_rate", "open or accept rate", "nonusers", "opened"),
             ("signup_rate", "sign-up rate", "opened", "signed"),
             ("activation_rate", "activation rate", "signed", "activated")]


def project(m, active, periods, period_days, churn, k_override=None):
    """Daily simulation of the loop alone. Returns list of (active, cumulative loop users) per period end."""
    k = loop_k(m) if k_override is None else k_override
    lam = k / period_days
    d1 = int(round(m["days_to_first_share"]))
    d2 = int(round(m["days_share_to_signup"]))
    surv = (1 - (churn or 0.0)) ** (1 / period_days)
    T = periods * period_days
    base = float(active)
    cohorts = [0.0] * (T + 1)      # new activated users joining each day
    pending = [0.0] * (T + d2 + 2)
    out, total_new = [], 0.0
    for t in range(1, T + 1):
        base *= surv
        for j in range(t):
            cohorts[j] *= surv
        eligible = base + sum(cohorts[j] for j in range(1, max(1, min(t, t - d1 + 1))))
        pending[t + d2] += eligible * lam
        cohorts[t] = pending[t]
        total_new += pending[t]
        if t % period_days == 0:
            out.append((base + sum(cohorts[: t + 1]), total_new))
    return out


# ---------------------------------------------------------------- output

def f2(x):
    return f"{x:,.2f}"


def f4(x):
    return f"{x:.4f}" if x < 0.1 else f"{x:.3f}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--events", help="share log CSV, one row per recipient (see assets/example_shares.csv)")
    p.add_argument("--active-users", type=nonneg_arg, required=True, help="active users (average over the log's dates)")
    p.add_argument("--shares-per-user", type=nonneg_arg, help="share actions per active user per period")
    p.add_argument("--recipients-per-share", type=nonneg_arg, help="recipients per share action")
    p.add_argument("--non-user-share", type=rate_arg, help="share of recipients who are not users")
    p.add_argument("--open-rate", type=rate_arg, help="share of non-user recipients who open or accept")
    p.add_argument("--signup-rate", type=rate_arg, help="share of those who open who sign up")
    p.add_argument("--activation-rate", type=rate_arg, help="share of those sign-ups who activate")
    p.add_argument("--days-to-first-share", type=nonneg_arg, help="days from a user's sign-up to their first share")
    p.add_argument("--days-share-to-signup", type=nonneg_arg, help="days from a share to the recipient's sign-up")
    p.add_argument("--shares-observed", type=pos_int_arg, help="share actions the rates were measured on")
    p.add_argument("--periods", type=pos_int_arg, default=6, help="periods to project (default 6)")
    p.add_argument("--period-days", type=pos_int_arg, default=30, help="days in a period (default 30)")
    p.add_argument("--churn", type=rate_arg, help="share of active users lost per period")
    p.add_argument("--ref-invites-per-user", type=nonneg_arg)
    p.add_argument("--ref-signup-rate", type=rate_arg)
    p.add_argument("--ref-activation-rate", type=rate_arg)
    p.add_argument("--ref-cycle-days", type=nonneg_arg)
    p.add_argument("--ref-invites-observed", type=pos_int_arg)
    p.add_argument("--ref-cost", type=nonneg_arg, help="reward cost per completed referral")
    p.add_argument("--currency", default="", help="currency code printed before amounts (default none)")
    a = p.parse_args()
    if a.active_users <= 0:
        die("--active-users must be above zero.")
    if a.periods * a.period_days > 3660:
        die("Projection too long: keep --periods x --period-days to ten years (3,660 days) or less.")
    cur = a.currency.strip().upper()
    money = lambda x: f"{cur + ' ' if cur else ''}{x:,.2f}"

    rate_flags = ["shares_per_user", "recipients_per_share", "non_user_share", "open_rate", "signup_rate",
                  "activation_rate", "days_to_first_share", "days_share_to_signup"]
    given = [f for f in rate_flags if getattr(a, f) is not None]
    if a.events:
        if given:
            die("Give either --events or the rate flags, not both: --" + given[0].replace("_", "-") + " was also given.")
        recs, shares = load_events(a.events)
        m = rates_from_events(recs, shares, a.active_users, a.period_days)
        if a.active_users < m["sharers_per_period"]:
            die(f"--active-users is {a.active_users:,.0f} but the log has about {m['sharers_per_period']:,.0f} distinct "
                f"sharers in a typical {a.period_days:g}-day period, and every sharer was an active user; give the "
                "average number of active users over the log's dates.")
        counts = m["counts"]
        source = (f"share log {a.events}: {counts['shares']:,} shares by {m['n_sharers']:,} sharers to "
                  f"{counts['recipients']:,} recipients, {m['span'][0]} to {m['span'][1]} ({m['span'][2]} days)")
    else:
        missing = [f for f in rate_flags if getattr(a, f) is None]
        if missing:
            die("Missing --" + ", --".join(x.replace("_", "-") for x in missing) + " (or give --events with a share log).")
        m = {f: getattr(a, f) for f in rate_flags}
        if m["recipients_per_share"] <= 0:
            die("--recipients-per-share must be above zero.")
        if a.shares_observed:
            S = a.shares_observed
            rec = S * m["recipients_per_share"]
            nu = rec * m["non_user_share"]
            op = nu * m["open_rate"]
            sg = op * m["signup_rate"]
            ac = sg * m["activation_rate"]
            counts = dict(shares=S, recipients=rec, nonusers=nu, opened=op, signed=sg, activated=ac)
            source = f"rates given, measured on {S:,} share actions"
        else:
            counts = None
            source = "rates given with no observed counts, so they are assumptions"
        m["d1_basis"] = "given"

    k = loop_k(m)
    period = a.period_days
    cycle = m["days_to_first_share"] + m["days_share_to_signup"]
    short = bool(m.get("short_span"))

    print("# Collaboration loop model\n")
    print(f"Source: {source}.\n")
    if short:
        print(f"- The log covers {m['span'][2]} days, fewer than one period ({period} days); shares per user per period "
              "is scaled up from a part period and may be off, so no compounding verdict is given.\n")

    print("## Loop rates\n")
    print("| Step | Rate | 90% interval | Based on |")
    print("|---|---|---|---|")
    print(f"| Share actions per active user per period ({period} days) | {f4(m['shares_per_user'])} | n/a | "
          f"{'measured' if a.events else 'given'} |")
    print(f"| Recipients per share | {f2(m['recipients_per_share'])} | n/a | {'measured' if a.events else 'given'} |")
    intervals = {}
    for key, name, den, num in RATE_KEYS:
        if counts:
            n = counts[den]
            kk = counts[num]
            lo, hi = wilson(kk, n)
            intervals[key] = (lo, hi)
            iv = f"{lo:.1%} to {hi:.1%}"
            basis = f"{kk:,.0f} of {n:,.0f}"
        else:
            iv, basis = "n/a", "assumed"
        print(f"| {name.capitalize()} | {m[key]:.1%} | {iv} | {basis} |")
    print(f"| Days from sign-up to first share | {m['days_to_first_share']:.0f} | n/a | "
          f"{'median, ' + m['d1_basis'] if a.events else 'given'} |")
    print(f"| Days from share to recipient's sign-up | {m['days_share_to_signup']:.0f} | n/a | "
          f"{'median' if a.events else 'given'} |")

    print("\n## What the loop produces\n")
    thin = counts is not None and counts["activated"] < MIN_ACTIVATED
    lo_k = hi_k = k
    chain = m["recipients_per_share"] * m["non_user_share"] * m["open_rate"] * m["signup_rate"] * m["activation_rate"]
    if thin:
        need = math.ceil(MIN_ACTIVATED / chain) if chain > 0 else None
        verdict = "too small to read"
        print(f"**Too small to read.** These rates rest on about {counts['activated']:.0f} activated sign-ups from "
              f"{counts['shares']:,.0f} share actions. At least {MIN_ACTIVATED} activated sign-ups are needed before the "
              "loop rate means anything"
              + (f"; at these rates, which are themselves built on too few sign-ups to trust, that is about {need:,} "
                 "share actions." if need else
                 "; with a zero rate in the chain, no number of shares gets there: check the logging first."))
        print("\nThe point estimate is not printed, because a number built on so few sign-ups would be read as a result.")
    else:
        if counts:
            lo_k = m["shares_per_user"] * m["recipients_per_share"]
            hi_k = lo_k
            for key, _, _, _ in RATE_KEYS:
                lo_k *= intervals[key][0]
                hi_k *= intervals[key][1]
        else:
            lo_k = hi_k = k
        print(f"- **New activated users per active user per period: {f4(k)}**"
              + (f" (conservative 90% range {f4(lo_k)} to {f4(hi_k)}, from the four rate intervals combined)." if counts else
                 " (assumed rates, no interval)."))
        print(f"- That is {k * a.active_users:,.1f} new activated users per period from {a.active_users:,.0f} active "
              f"users, or {k:.2%} of the base.")
        print(f"- Cycle time: {cycle:.0f} days ({m['days_to_first_share']:.0f} to a new user's first share, plus "
              f"{m['days_share_to_signup']:.0f} from share to the recipient's sign-up). It sets how soon new users "
              "arrive and start sharing in turn, not how many each active user brings per period.")
        if a.churn is None:
            verdict = "compounding not judged (no churn given)"
        elif short:
            verdict = "cannot tell yet"
        elif lo_k > a.churn and lo_k > 0:
            verdict = "loop compounds on its own"
        elif hi_k == 0:
            verdict = "no loop measured"
        elif hi_k < a.churn:
            verdict = "loop adds users but does not compound"
        else:
            verdict = "cannot tell yet"
        low_txt = f"even the low end of the range ({f4(lo_k)})" if counts else f"the loop rate ({f4(k)})"
        high_txt = f"even the high end of the range ({f4(hi_k)})" if counts else f"the loop rate ({f4(k)})"
        if verdict == "loop compounds on its own":
            why = f"{low_txt} is above the {a.churn:.1%} of users lost per period, so it more than replaces them"
        elif verdict == "no loop measured":
            why = ("the loop rate is zero: no recipient in the log signed up and became active, so sharing brings "
                   "no new users at all. Check the share logging before reading this as a product fact")
        elif verdict == "loop adds users but does not compound":
            why = (f"{high_txt} is below the {a.churn:.1%} of users lost per period, "
                   "so without other channels the base shrinks")
        elif verdict == "cannot tell yet" and short:
            why = (f"the log covers only {m['span'][2]} days, less than one {period}-day period, so the share rate is "
                   "scaled up from a part period; collect at least one full period of shares")
        elif verdict == "cannot tell yet":
            why = (f"the range ({f4(lo_k)} to {f4(hi_k)}) is not clearly above or below churn of {a.churn:.1%} per "
                   "period; more share data narrows it")
        else:
            why = "give --churn to compare the loop with the users lost each period"
        why = why[0].upper() + why[1:] + "."
        if not counts:
            why += (" These rates are assumptions with no observed counts, so this is a planning figure; give "
                    "--shares-observed or a share log to get an interval.")
        print(f"\n**Verdict: {verdict}.** {why}")

        print(f"\n## Projection, loop only, {a.periods} periods\n")
        proj = project(m, a.active_users, a.periods, period, a.churn)
        print(f"Starting from {a.active_users:,.0f} active users"
              + (f", losing {a.churn:.1%} per period" if a.churn is not None else ", with no churn (this overstates the base)")
              + ". New users from other channels are left out on purpose.\n")
        print("| Period | Active users at end | Activated users from the loop, cumulative |")
        print("|---|---|---|")
        for i, (act, cum) in enumerate(proj, 1):
            print(f"| {i} | {act:,.0f} | {cum:,.0f} |")

        print("\n## Inputs and the compounding line\n")
        print("The loop rate is the product of the six inputs below, so raising any one of them by 20% raises the loop "
              "rate by 20%, except where a rate would pass 100% and is capped there. This table does not rank the "
              "inputs: choose the lever on how far each can really move and what it costs to move it (see SKILL.md). "
              "The last column is the value one input would need, with the others unchanged, for the loop rate "
              "(point estimate, not the range) to pass churn on its own.\n")
        print("| Input | Now | After +20% | Loop rate after | Needed alone to pass churn |")
        print("|---|---|---|---|---|")
        rate_keys = {r[0] for r in RATE_KEYS}
        for key, label in [("shares_per_user", "Share actions per user per period"),
                           ("recipients_per_share", "Recipients per share"),
                           ("non_user_share", "Share of recipients who are not users"),
                           ("open_rate", "Open or accept rate"),
                           ("signup_rate", "Sign-up rate"),
                           ("activation_rate", "Activation rate")]:
            is_rate = key in rate_keys
            show = (lambda x: f"{x:.1%}") if is_rate else f2 if key == "recipients_per_share" else f4
            mm = dict(m)
            mm[key] = min(1.0, m[key] * 1.2) if is_rate else m[key] * 1.2
            capped = " (capped)" if is_rate and m[key] * 1.2 > 1.0 else ""
            others = dict(m)
            others[key] = 1.0
            rest = loop_k(others)
            if a.churn is None:
                need = "n/a (no churn given)"
            elif rest == 0:
                need = "not reachable (another input is zero)"
            elif a.churn == 0:
                need = "any value above zero"
            else:
                nv = a.churn / rest
                need = (f"not reachable (would need {nv:.0%})" if is_rate and nv >= 1.0 else f"above {show(nv)}")
            print(f"| {label} | {show(m[key])} | {show(mm[key])}{capped} | {f4(loop_k(mm))} | {need} |")
        if counts:
            widest = max(RATE_KEYS, key=lambda r: (intervals[r[0]][1] - intervals[r[0]][0]) / max(m[r[0]], 1e-9))
            lo, hi = intervals[widest[0]]
            print(f"\nThe least certain rate is the **{widest[1]}** ({lo:.1%} to {hi:.1%}): measure it on more shares "
                  "before acting on it.")

    ref = [a.ref_invites_per_user, a.ref_signup_rate, a.ref_activation_rate, a.ref_cycle_days]
    if any(x is not None for x in ref):
        if any(x is None for x in ref):
            die("For the referral comparison give all of --ref-invites-per-user, --ref-signup-rate, "
                "--ref-activation-rate and --ref-cycle-days.")
        rk = a.ref_invites_per_user * a.ref_signup_rate * a.ref_activation_rate
        print("\n## Collaboration loop and referral loop side by side\n")
        ref_thin = False
        ref_basis = "assumed"
        r_lo = r_hi = rk
        if a.ref_invites_observed:
            n_inv = a.ref_invites_observed
            ref_sign = n_inv * a.ref_signup_rate
            ref_act = ref_sign * a.ref_activation_rate
            ref_thin = ref_act < MIN_ACTIVATED
            ref_basis = f"about {ref_act:,.0f} activated referrals from {n_inv:,} invites"
            s_lo, s_hi = wilson(ref_sign, n_inv)
            v_lo, v_hi = wilson(ref_act, ref_sign)
            r_lo = a.ref_invites_per_user * s_lo * v_lo
            r_hi = a.ref_invites_per_user * s_hi * v_hi
        collab_basis = ("assumed" if not counts else
                        f"about {counts['activated']:,.0f} activated sign-ups from {counts['shares']:,.0f} shares")
        print("| | Collaboration loop | Referral loop |")
        print("|---|---|---|")
        ck = "Too small to read" if thin else f4(k)
        rkt = "Too small to read" if ref_thin else f4(rk)
        print(f"| New activated users per active user per period | {ck} | {rkt} |")
        ckr = "n/a" if thin else (f"{f4(lo_k)} to {f4(hi_k)}" if counts else "none (assumed)")
        rkr = "n/a" if ref_thin else (f"{f4(r_lo)} to {f4(r_hi)}" if a.ref_invites_observed else "none (assumed)")
        print(f"| Conservative 90% range | {ckr} | {rkr} |")
        print(f"| New per period from {a.active_users:,.0f} active users | "
              f"{'n/a' if thin else f'{k * a.active_users:,.1f}'} | {'n/a' if ref_thin else f'{rk * a.active_users:,.1f}'} |")
        print(f"| Cycle time, days | {cycle:.0f} | {a.ref_cycle_days:.0f} |")
        if a.ref_cost is None:
            rcost = "not given"
        elif ref_thin:
            rcost = "n/a"
        else:
            on_signup = a.ref_invites_per_user * a.ref_signup_rate * a.active_users * a.ref_cost
            rcost = (f"{money(rk * a.active_users * a.ref_cost)} if paid on activation; "
                     f"{money(on_signup)} if paid on sign-up")
        print(f"| Reward cost per period | none | {rcost} |")
        print(f"| Evidence | {collab_basis} | {ref_basis} |")
        if not thin and not ref_thin:
            top, low = max(k, rk), min(k, rk)
            reason = None
            if not counts and not a.ref_invites_observed:
                reason = "both sides rest on assumed rates"
            elif top == 0 or (top - low) / top <= 0.10:
                reason = f"the two loop rates ({f4(k)} and {f4(rk)}) are within 10% of each other"
            elif lo_k <= r_hi and r_lo <= hi_k:
                reason = f"the two ranges overlap ({f4(lo_k)} to {f4(hi_k)} against {f4(r_lo)} to {f4(r_hi)})"
            if reason:
                print(f"\n**No material difference** between the two loops on these rates: {reason}. Decide on cost "
                      "and on which loop the team can change, not on this comparison.")
            else:
                bigger = "collaboration" if k > rk else "referral"
                print(f"\nOn these rates the {bigger} loop brings more new activated users per period ({f4(top)} against "
                      f"{f4(low)}), and the ranges do not overlap."
                      + (" One side rests on assumed rates, so this is a planning figure." if not counts or
                         not a.ref_invites_observed else ""))
            print("\nThe two loops are not independent: a user acquired through one can send through the other, and "
                  "Dropbox joined them by putting a referral line in the shared-folder email. Attribute each new user "
                  "to one loop only (see references/attribution-plan.md) before adding them up.")
        print("\nIf the referral rates count invites, sign-ups or activations differently from the share log, the "
              "comparison is not like for like. Check the definitions first.")

    print("\n## What this does not show\n")
    print("- Whether the loop causes the sign-ups. Some recipients would have signed up anyway; only a test that "
          "changes the share flow (for example what a recipient can do before signing up) measures the effect.")
    print("- Saturation. The share of recipients who are not users falls as the product spreads through a team or "
          "school; this model holds it fixed.")
    print("- Repeat sharing beyond the average. The model uses an average share rate for every active user; in most "
          "products a few heavy sharers send most shares.")
    print("- The value of users who never sign up but view shared work. They are exposure, not accounts.")
    print("- Time to first share counts only users who did share; users who never share are in the share rate, not "
          "in the delay.")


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
