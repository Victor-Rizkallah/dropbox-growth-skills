#!/usr/bin/env python3
"""Score candidate referral reward units against the free and paid plans.

Standard library only (Python 3.8+). Output is Markdown on stdout.

The question this answers: if a referral pays BOTH sides in the product's own
unit (storage, minutes, credits, seats, projects), is a given reward big enough
to notice, small enough not to replace the paid plan, capped, cheap enough to
give, and not worth faking? This is Dropbox's 2008 to 2012 design, scored with
your numbers. It does not estimate how many referrals you will get or whether
they are incremental.

INPUT: one CSV row per candidate reward.

    candidate,unit,reward_kind,free_allowance,paid_allowance,paid_price,
    reward_referrer,reward_invitee,cap_referrals,unit_cost,utilisation,
    utilisation_basis,cash_out,fake_cost

  candidate          unique name for the option
  unit               what is given (GB, minutes, credits, seats)
  reward_kind        recurring  the allowance is raised for as long as the
                                account exists (Dropbox's storage bonus,
                                extra credits every month)
                     one-off    a block of units, used up once
  free_allowance     what the free plan gives, in the unit (must be above 0)
  paid_allowance     what the cheapest paid plan gives, in the unit
  paid_price         price of that paid plan per month
  reward_referrer    units the sender gets per completed referral
  reward_invitee     units the new user gets
  cap_referrals      most rewarded referrals per account, or "none"
  unit_cost          marginal cost of one unit: per unit per month when
                     recurring, per unit used when one-off
  utilisation        expected share of granted units actually used, as a
                     fraction (0.4) or a percentage with the sign ("40%")
  utilisation_basis  number of accounts that utilisation was measured on;
                     blank if it is a guess
  cash_out           yes if the units can be cashed out, sold or moved to
                     another account; no otherwise
  fake_cost          what it costs one person to fake the qualifying action
                     once (a new device, a phone number, a paid sign-up),
                     net of any real cost or benefit the action brings them

  Optional column:
  unit_value         money value of one unit for a month (for a one-off
                     reward, of one unit used once). Give it when the paid
                     plan bundles more than this unit. Blank or absent: one
                     unit is valued at paid_price / paid_allowance, as if the
                     whole plan price paid for this unit alone.

    python reward_sizing.py assets/example_candidates.csv --currency USD

A faker owns both accounts, so one fake referral earns the sender's reward
plus the new account's own reward. A recurring reward is judged on the share
of the paid allowance a free account at the cap reaches; a one-off reward on
how many months of the gap between free and paid the capped total replaces.

Verdicts, one per candidate, from this fixed list (first failing check wins):
  cash in disguise, uncapped, eats into the paid plan, pays fraudsters,
  one-sided, too small to notice, too costly, fits near a limit, fits
"""
import argparse
import csv
import math
import sys

VERDICTS = [
    "cash in disguise",
    "uncapped",
    "eats into the paid plan",
    "pays fraudsters",
    "one-sided",
    "too small to notice",
    "too costly",
    "fits near a limit",
    "fits",
]
REQUIRED = ["candidate", "unit", "reward_kind", "free_allowance", "paid_allowance", "paid_price",
            "reward_referrer", "reward_invitee", "cap_referrals", "unit_cost", "utilisation",
            "utilisation_basis", "cash_out", "fake_cost"]
MIN_BASIS = 50          # accounts needed before a measured utilisation is trusted
NEAR = 0.8              # within 80% of a limit counts as "near"
CASHLIKE = 0.30         # unit cost above this share of the price per unit is closer to cash than spare capacity
FITS = ("fits", "fits near a limit")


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


# ---------------------------------------------------------------- input

def load(path):
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError as e:
        die(f"Cannot read {path}: {e.strerror or e}.")
    with f:
        text = f.read()
    if not text.strip():
        die(f"{path} is empty. Expected a header row with: {', '.join(REQUIRED)}.")
    rows = list(csv.reader(text.splitlines()))
    rows = [r for r in rows if any(c.strip() for c in r)]
    header = [c.strip().lower() for c in rows[0]]
    if len(header) == 1 and (";" in header[0] or "\t" in header[0]):
        die(f"{path} looks semicolon- or tab-separated (the header is one column). Save it as a comma-separated CSV.")
    missing = [c for c in REQUIRED if c not in header]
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
    names = [d["candidate"] for d in out]
    for d in out:
        if not d["candidate"]:
            die(f"Row {d['_row']}: candidate is blank.")
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        die(f"Candidate name(s) used more than once: {', '.join(dup)}. Give each option a unique name.")
    return out


def number(d, col, positive=False, allow_blank=False):
    v = d[col]
    if v == "":
        if allow_blank:
            return None
        die(f"Row {d['_row']}: {col} is blank.")
    if "," in v:
        die(f"Row {d['_row']}: {col} is '{v}'. Write numbers without commas: a decimal point for decimals (1.5), nothing for thousands (1500).")
    try:
        x = float(v)
    except ValueError:
        die(f"Row {d['_row']}: {col} is '{v}', expected a number.")
    if not math.isfinite(x):
        die(f"Row {d['_row']}: {col} is '{v}', expected a finite number.")
    if x < 0:
        die(f"Row {d['_row']}: {col} is {v}; it cannot be negative.")
    if positive and x == 0:
        die(f"Row {d['_row']}: {col} is 0; it must be above zero.")
    return x


def rate(d, col):
    v = d[col]
    if v == "":
        die(f"Row {d['_row']}: {col} is blank.")
    pct = v.endswith("%")
    core = v[:-1].strip() if pct else v
    if "," in core:
        die(f"Row {d['_row']}: {col} is '{v}'. Use a decimal point, not a comma.")
    try:
        x = float(core)
    except ValueError:
        die(f"Row {d['_row']}: {col} is '{v}', expected a fraction such as 0.4 or a percentage such as 40%.")
    if not math.isfinite(x):
        die(f"Row {d['_row']}: {col} is '{v}', expected a finite number.")
    if pct:
        x /= 100
    if x < 0 or x > 1:
        die(f"Row {d['_row']}: {col} is '{v}'. Give a fraction from 0 to 1 (0.4) or a percentage with the sign (40%). "
            "A bare 40 is refused because it is ambiguous.")
    return x


def label(d, col, allowed):
    v = d[col].strip().lower()
    if v not in allowed:
        die(f"Row {d['_row']}: {col} is '{d[col]}'. Allowed values: {', '.join(allowed)}.")
    return v


def parse(d):
    c = {"name": d["candidate"], "unit": d["unit"] or "units", "row": d["_row"]}
    c["kind"] = label(d, "reward_kind", ["recurring", "one-off"])
    c["free"] = number(d, "free_allowance", positive=True)
    c["paid"] = number(d, "paid_allowance", positive=True)
    c["price"] = number(d, "paid_price", positive=True)
    c["r_ref"] = number(d, "reward_referrer")
    c["r_inv"] = number(d, "reward_invitee")
    if c["r_ref"] == 0 and c["r_inv"] == 0:
        die(f"Row {d['_row']}: both rewards are 0; there is nothing to score.")
    capv = d["cap_referrals"].strip().lower()
    if capv in ("none", "unlimited", "no cap"):
        c["cap"] = None
    else:
        cap = number(d, "cap_referrals", positive=True)
        if cap != int(cap):
            die(f"Row {d['_row']}: cap_referrals is '{d['cap_referrals']}'; it must be a whole number or 'none'.")
        c["cap"] = int(cap)
    c["cost"] = number(d, "unit_cost")
    c["util"] = rate(d, "utilisation")
    b = number(d, "utilisation_basis", allow_blank=True)
    if b is not None and b != int(b):
        die(f"Row {d['_row']}: utilisation_basis is '{d['utilisation_basis']}'; it must be a whole number of accounts.")
    c["basis"] = None if b is None else int(b)
    c["cash"] = label(d, "cash_out", ["yes", "no"]) == "yes"
    c["fake"] = number(d, "fake_cost")
    if c["paid"] <= c["free"]:
        die(f"Row {d['_row']}: the paid plan ({c['paid']:g}) must give more than the free plan ({c['free']:g}).")
    c["value_given"] = d.get("unit_value", "") != ""
    if c["value_given"]:
        c["value"] = number(d, "unit_value", positive=True)
        if c["value"] > c["price"]:
            die(f"Row {d['_row']}: unit_value is {d['unit_value']}, more than the whole paid plan costs a month "
                f"({d['paid_price']}); give the value of one unit, not of the plan.")
    else:
        c["value"] = c["price"] / c["paid"]
    return c


# ---------------------------------------------------------------- scoring

def gap_room(c, ceiling, om):
    """Most units a free account may gain from referrals in all before it eats into the paid plan."""
    if c["kind"] == "one-off":
        return om * (c["paid"] - c["free"])
    return ceiling * c["paid"] - c["free"]


def measure(c, floor, ceiling, max_cost, om, util_override=None, fake_override=None):
    """All numbers and the verdict for one candidate under given limits."""
    m = {}
    one_off = c["kind"] == "one-off"
    months = 1 if one_off else 12
    measured = c["basis"] is not None and c["basis"] >= MIN_BASIS
    util = util_override if util_override is not None else (c["util"] if measured else 1.0)
    fake = fake_override if fake_override is not None else c["fake"]
    m["util_used"] = util
    m["notice_ref"] = c["r_ref"] / c["free"]
    m["notice_inv"] = c["r_inv"] / c["free"]
    m["notice"] = min(x for x in (m["notice_ref"], m["notice_inv"]) if x > 0)
    m["one_sided"] = c["r_ref"] == 0 or c["r_inv"] == 0
    m["maxed"] = None if c["cap"] is None else c["free"] + c["cap"] * c["r_ref"]
    m["cannibal"] = None if m["maxed"] is None else m["maxed"] / c["paid"]
    # one-off: months of the gap between free and paid that the capped total stands in for
    m["gap_months"] = None if c["cap"] is None else c["cap"] * c["r_ref"] / (c["paid"] - c["free"])
    if c["cap"] is None:
        over, near_paid = False, False
    elif one_off:
        over, near_paid = m["gap_months"] > om, m["gap_months"] > NEAR * om
    else:
        over, near_paid = m["cannibal"] > ceiling, m["cannibal"] > NEAR * ceiling
    m["cost_year"] = (c["r_ref"] + c["r_inv"]) * c["cost"] * util * months
    m["cost_year_full"] = (c["r_ref"] + c["r_inv"]) * c["cost"] * months
    m["cost_vs_plan"] = m["cost_year"] / (c["price"] * 12)
    m["cost_share"] = c["cost"] / c["value"]           # unit cost against what a unit is worth
    # A faker owns both accounts, so one fake referral is worth both rewards to them.
    sender_gain = c["r_ref"] * c["value"] * months
    gain_one = (c["r_ref"] + c["r_inv"]) * c["value"] * months
    m["gain_fake"] = gain_one
    if c["cash"] or c["cap"] is None:
        m["gain_account"] = None
    else:
        m["gain_account"] = min(c["cap"] * sender_gain, c["price"] * 12)
    m["fake"] = fake
    # verdict, first failing check wins
    near = []
    if c["cash"]:
        v = "cash in disguise"
    elif c["cap"] is None:
        v = "uncapped"
    elif over:
        v = "eats into the paid plan"
    elif gain_one > fake:
        v = "pays fraudsters"
    elif m["one_sided"]:
        v = "one-sided"
    elif m["notice"] < floor:
        v = "too small to notice"
    elif max_cost is not None and m["cost_year"] > max_cost:
        v = "too costly"
    else:
        if near_paid:
            near.append("one-off months limit" if one_off else "paid-plan ceiling")
        if fake > 0 and gain_one > NEAR * fake:
            near.append("faking cost")
        if m["notice"] < floor / NEAR:
            near.append("noticeability floor")
        if max_cost is not None and m["cost_year"] > NEAR * max_cost:
            near.append("cost limit")
        v = "fits near a limit" if near else "fits"
    fails = []
    if c["cash"]:
        fails.append("cash in disguise")
    if c["cap"] is None:
        fails.append("uncapped")
    elif over:
        fails.append("eats into the paid plan")
    if gain_one > fake:
        fails.append("pays fraudsters")
    if m["one_sided"]:
        fails.append("one-sided")
    if m["notice"] < floor:
        fails.append("too small to notice")
    if max_cost is not None and m["cost_year"] > max_cost:
        fails.append("too costly")
    m["verdict"], m["near"], m["fails"] = v, near, fails
    return m


def workable_range(c, floor, ceiling, om):
    """Sender reward range at the current cap, with the new user's reward held where it is."""
    lo = floor * c["free"]
    hi = None if c["cap"] is None else gap_room(c, ceiling, om) / c["cap"]
    months = 12 if c["kind"] == "recurring" else 1
    fraud_hi = None
    if not c["cash"]:
        per_unit = c["value"] * months
        fraud_hi = c["fake"] / per_unit - c["r_inv"] if per_unit > 0 else None
    return lo, hi, fraud_hi


def sensitivity(c, floor, ceiling, max_cost, om, base):
    """Smallest move (up to 50% either way) in one assumed input that takes the candidate into or out of a fit."""
    moves = [0.5, 0.75, 0.9, 1.1, 1.25, 1.5]
    fits_now = base in FITS
    tests = []

    def try_input(name, fn):
        for mlt in sorted(moves, key=lambda x: abs(math.log(x))):
            v = fn(mlt)["verdict"]
            if (v in FITS) != fits_now:
                tests.append((name, (mlt, v)))
                return

    base_util = c["util"] if c["basis"] and c["basis"] >= MIN_BASIS else 1.0
    try_input("utilisation", lambda k: measure(c, floor, ceiling, max_cost, om,
                                                util_override=min(1.0, max(0.0, base_util * k))))
    try_input("cost of faking", lambda k: measure(c, floor, ceiling, max_cost, om, fake_override=c["fake"] * k))
    try_input("noticeability floor", lambda k: measure(c, floor * k, ceiling, max_cost, om))
    if c["kind"] == "one-off":
        try_input("one-off months limit", lambda k: measure(c, floor, ceiling, max_cost, om * k))
    else:
        try_input("paid-plan ceiling", lambda k: measure(c, floor, ceiling * k, max_cost, om))
    if max_cost is not None:
        try_input("cost limit", lambda k: measure(c, floor, ceiling, max_cost * k, om))
    tests.sort(key=lambda t: abs(math.log(t[1][0])))
    return tests[0] if tests else None


# ---------------------------------------------------------------- output

def money(x, cur):
    return f"{cur + ' ' if cur else ''}{x:,.2f}"


def money_unit(x, cur):
    # unit values are often fractions of a cent; show enough places to see them
    if x >= 1 or x == 0:
        return money(x, cur)
    s = f"{x:.4f}".rstrip("0")
    if len(s.split(".")[1]) < 2:
        s = f"{x:.2f}"
    return f"{cur + ' ' if cur else ''}{s}"


def pct(x):
    if x is None:
        return "n/a"
    return f"{x:.0%}" if abs(x * 100 - round(x * 100)) < 0.05 else f"{x:.1%}"


def amt(x):
    return f"{x:,.0f}" if abs(x - round(x)) < 1e-9 else f"{x:,.2f}"


def share_arg(text):
    """A share given as 0.1 or 10%. Anything else is refused later with the value as typed."""
    s = text.strip()
    try:
        return float(s[:-1]) / 100.0 if s.endswith("%") else float(s)
    except ValueError:
        raise argparse.ArgumentTypeError(f"'{text}' is not a share; write 0.1 or 10%")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", help="CSV with one row per candidate reward (see assets/example_candidates.csv)")
    p.add_argument("--currency", default="", help="currency code printed before amounts, e.g. EUR (default: none)")
    p.add_argument("--notice-floor", type=share_arg, default=0.10,
                   help="smallest reward per side, as a share of the free allowance, that users notice (default 0.10)")
    p.add_argument("--paid-ceiling", type=share_arg, default=0.40,
                   help="largest share of the cheapest paid allowance a maxed-out free account may reach (default 0.40)")
    p.add_argument("--max-cost", type=float, default=None,
                   help="most you will spend per completed referral per year; without it cost is shown but not judged")
    p.add_argument("--one-off-months", type=float, default=3.0,
                   help="most months of the gap between free and paid that a one-off reward at the cap may replace "
                        "(default 3)")
    a = p.parse_args()
    for nm, v in (("--notice-floor", a.notice_floor), ("--paid-ceiling", a.paid_ceiling)):
        if not math.isfinite(v) or not 0 < v < 1:
            die(f"{nm} is {v}; give a fraction between 0 and 1, such as 0.1.")
    if a.max_cost is not None and (not math.isfinite(a.max_cost) or a.max_cost <= 0):
        die(f"--max-cost is {a.max_cost}; it must be a positive number.")
    if not math.isfinite(a.one_off_months) or a.one_off_months <= 0:
        die(f"--one-off-months is {a.one_off_months}; it must be a positive number of months, such as 3.")
    cur = a.currency.strip().upper()
    om = a.one_off_months

    cands = [parse(d) for d in load(a.csv)]
    res = [(c, measure(c, a.notice_floor, a.paid_ceiling, a.max_cost, om)) for c in cands]

    print("# Reward unit scorecard\n")
    print(f"- Noticeability floor: reward per side at least {a.notice_floor:.0%} of the free allowance.")
    print(f"- Paid-plan ceiling, recurring rewards: a free account at the referral cap stays at or below "
          f"{a.paid_ceiling:.0%} of the cheapest paid allowance.")
    print(f"- Paid-plan limit, one-off rewards: the capped total replaces at most {om:g} month(s) of the gap between "
          "the free and paid allowances.")
    print("- Faking: the most one fake referral can earn must stay below what it costs to fake the qualifying action. "
          "A faker owns both accounts, so this counts the sender's reward and the new account's own reward.")
    print("- Cost limit: " + (f"{money(a.max_cost, cur)} per completed referral per year." if a.max_cost
                              else "not given, so cost is shown but not judged."))
    print(f"- Utilisation is used as given only when measured on at least {MIN_BASIS} accounts; otherwise cost is "
          "computed at full use (every granted unit used) and marked.")
    unvalued = [c["name"] for c in cands if not c["value_given"]]
    if unvalued:
        print(f"- No unit_value for {', '.join(unvalued)}: one unit is valued at the paid price divided by the paid "
              "allowance, as if the whole plan price paid for this unit alone. If the plan bundles other things, give "
              "unit_value; the faking check depends on it.")
    print()

    print("| Candidate | Reward per side (sender / new user) | As share of free | Free account at cap | Against paid plan | Cost per completed referral, first year | Most one fake earns | Faking costs | Verdict |")
    print("|---|---|---|---|---|---|---|---|---|")
    order = sorted(res, key=lambda t: (0 if t[1]["verdict"] == "fits" else 1 if t[1]["verdict"] == "fits near a limit" else 2,
                                       t[1]["cost_year"]))
    for c, m in order:
        u = c["unit"]
        cap_txt = "no cap" if m["maxed"] is None else f"{amt(m['maxed'])} {u} ({c['cap']} referrals)"
        if m["maxed"] is None:
            paid_txt = "n/a"
        elif c["kind"] == "one-off":
            paid_txt = f"{m['gap_months']:.1f} months of the gap"
        else:
            paid_txt = f"{pct(m['cannibal'])} of paid"
        cost_txt = money(m["cost_year"], cur) + ("" if c["basis"] and c["basis"] >= MIN_BASIS else " (full use)")
        print(f"| {c['name']} | {amt(c['r_ref'])} / {amt(c['r_inv'])} {u} ({c['kind']}) | "
              f"{pct(m['notice_ref'])} / {pct(m['notice_inv'])} | {cap_txt} | {paid_txt} | "
              f"{cost_txt} | {money(m['gain_fake'], cur)} | {money(m['fake'], cur)} | **{m['verdict']}** |")

    print("\n## Per candidate\n")
    for c, m in order:
        u = c["unit"]
        print(f"### {c['name']}: {m['verdict']}\n")
        if m["verdict"] == "cash in disguise":
            print("- The units can be cashed out, sold or moved to another account, so they work like money: users think "
                  "in market terms, and every fake account is worth its full value to someone else. A same-device check "
                  "will not stop a fraud ring selling them. Make the units non-transferable or drop this option.")
        if m["verdict"] == "uncapped":
            print("- No cap on rewarded referrals. One account can climb past the paid plan, and one fraudster can farm "
                  "without limit. Dropbox capped the referral bonus throughout (at 3 GB, then 8 GB, then 16 GB). Set a cap; "
                  "the workable range below shows what keeps a capped account under the ceiling.")
        if m["one_sided"]:
            side = "sender" if c["r_ref"] == 0 else "new user"
            print(f"- The {side} gets nothing. This play pays both sides, so the sender is giving rather than selling; "
                  "give both sides a reward, or use a standard one-sided design and expect a weaker ask.")
        if m["cannibal"] is not None:
            if c["kind"] == "one-off":
                print(f"- The capped total of {amt(c['cap'] * c['r_ref'])} {u} is a one-off block: it stands in for about "
                      f"{m['gap_months']:.1f} month(s) of the gap between the free and paid allowances "
                      f"({amt(c['paid'] - c['free'])} {u} a month), against a limit of {om:g}. In the month it is spent a "
                      f"free account holds {amt(m['maxed'])} {u}, {pct(m['cannibal'])} of the paid plan's {amt(c['paid'])}.")
            else:
                print(f"- A free account at the cap holds {amt(m['maxed'])} {u}, {pct(m['cannibal'])} of the cheapest paid "
                      f"plan's {amt(c['paid'])}.")
        print(f"- Each side's reward is {pct(m['notice_ref'])} (sender) and {pct(m['notice_inv'])} (new user) of the "
              f"free allowance of {amt(c['free'])} {u}.")
        vbasis = "unit_value as given" if c["value_given"] else "paid price over paid allowance"
        cs_line = (f"- Unit cost is {pct(m['cost_share'])} of what one unit is worth ({money_unit(c['value'], cur)}, "
                   f"{vbasis}).")
        if m["cost_share"] > CASHLIKE:
            cs_line += (f" Above {CASHLIKE:.0%}, the reward is closer to cash than to spare capacity: judge it with "
                        "`--max-cost` and prefer small one-off capped grants.")
        print(cs_line)
        util_note = (f"utilisation {c['util']:.0%}, measured on {c['basis']:,} accounts" if c["basis"] and c["basis"] >= MIN_BASIS
                     else f"full use, because the utilisation of {c['util']:.0%} is "
                          + ("a guess" if c["basis"] is None else f"measured on only {c['basis']} accounts")
                          + f" (Too small to read; at least {MIN_BASIS} needed). At {c['util']:.0%} it would be "
                          + money((c['r_ref'] + c['r_inv']) * c['cost'] * c['util'] * (12 if c['kind'] == 'recurring' else 1), cur))
        print(f"- Cost per completed referral in the first year: {money(m['cost_year'], cur)} ({util_note}). "
              f"That is {pct(m['cost_vs_plan'])} of a year of the paid plan.")
        if not c["cash"]:
            acct = ("" if m["gain_account"] is None or c["r_ref"] == 0 else
                    f" One account can gain at most {money(m['gain_account'], cur)} a year in all, because past that it is "
                    "cheaper to buy the paid plan.")
            print(f"- One fake referral earns its maker {money(m['gain_fake'], cur)} (the sender's reward plus the fake "
                  f"account's own reward, which the faker also owns, at {money_unit(c['value'], cur)} per unit) against "
                  f"{money(m['fake'], cur)} to fake the qualifying action.{acct}")
        lo, hi, fhi = workable_range(c, a.notice_floor, a.paid_ceiling, om)
        bounds = [hi] if hi is not None else []
        if fhi is not None:
            bounds.append(fhi)
        limit_name = "one-off months limit" if c["kind"] == "one-off" else "paid-plan ceiling"
        room = gap_room(c, a.paid_ceiling, om)
        if bounds:
            top = min(bounds)
            if top >= lo:
                print(f"- Workable sender reward at this cap, with the new user's reward at {amt(c['r_inv'])} {u}: "
                      f"{amt(lo)} to {amt(top)} {u} (floor from noticeability; top from the "
                      f"{limit_name if hi is not None and top == hi else 'faking cost'}).")
            else:
                print(f"- No sender reward fits at this cap: the smallest noticeable reward ({amt(lo)} {u}) is above the "
                      f"largest the limits allow ({amt(max(0.0, top))} {u}).")
                fixes = []
                if hi is not None and hi < lo and c["r_ref"] > 0:
                    cap_ok = math.floor(room / c["r_ref"]) if room > 0 else 0
                    fixes.append(f"at the current sender reward of {amt(c['r_ref'])} {u}, a cap of {cap_ok} referral(s) "
                                 f"keeps a capped account within the {limit_name}" if cap_ok >= 1 else
                                 "the free plan alone is already near the ceiling, so any referral bonus in this unit "
                                 "competes with the paid plan; choose another unit")
                if fhi is not None and fhi < 0:
                    fixes.append("the new user's reward alone is worth more to a faker than faking costs: lower it, or "
                                 "qualify on an install or first real use, not on sign-up")
                elif fhi is not None and fhi < lo:
                    fixes.append("raise the cost of faking: qualify on an install or first real use, not on sign-up")
                if fixes:
                    print("  To fix: " + "; ".join(fixes) + ".")
            if hi is not None and hi < 1:
                months = 12 if c["kind"] == "recurring" else 1
                print(f"- If {u} only come in whole numbers, a reward of 1 per side needs a cap of "
                      f"{max(0, math.floor(room))} referral(s) or fewer to stay within the {limit_name}"
                      + (", and qualifying on a harder action, since one fake would earn more than faking costs."
                         if not c["cash"] and 2 * c["value"] * months > c["fake"] else "."))
        others = [f for f in m["fails"] if f != m["verdict"]]
        if others:
            print("- Also fails: " + ", ".join(others) + ". Fix these too before rerunning.")
        if m["near"]:
            print("- Close to: " + ", ".join(m["near"]) + " (within 80% of the limit).")
        flip = sensitivity(c, a.notice_floor, a.paid_ceiling, a.max_cost, om, m["verdict"])
        fits_now = m["verdict"] in FITS
        if flip:
            nm, (mlt, nv) = flip
            print(f"- Most sensitive input: **{nm}**. Moving it by {mlt - 1:+.0%} "
                  + (f"takes it out of a fit, to '{nv}'." if fits_now else f"makes it fit ('{nv}')."))
        elif fits_now:
            print("- Sensitivity: no single input moved by up to 50% either way takes it out of a fit.")
        else:
            print("- Sensitivity: no single input moved by up to 50% either way makes it fit; fix the checks above.")
        print()

    print("## Dropbox reference lines (our arithmetic on documented terms, not Dropbox's figures)\n")
    print("| Terms | Reward per side as share of free | Free account at cap | As share of cheapest paid |")
    print("|---|---|---|---|")
    print("| 2008 to Apr 2012: 0.25 GB each side, 2 GB free | 12.5% | n/a | n/a |")
    print("| From about Mar 2010: 8 GB referral cap (32 referrals), Pro 50 GB | 12.5% | 10 GB | 20% |")
    print("| From 3 Apr 2012: 0.5 GB each side, 16 GB cap (32 referrals), Pro 50 GB | 25% | 18 GB | 36% |")
    print("| Same, against the 100 GB Pro plan reported in Jul 2012 (one press headline) | 25% | 18 GB | 18% |")
    print("\nThe 8 GB cap from about March 2010 rests on a user forum post and a press report, not a Dropbox page. "
          "The 2 / 0.25 / 50 ratio is from Ivan Kirigin's 2013 talk. The invitee's own bonus is left out of the "
          "'at cap' column here and in your table. Dropbox never published the cost of storage it gave away, or how much "
          "of it was used.")

    print("\n## What this does not show\n")
    print("- How many referrals any reward will produce, or how many of them are new users who would not have come "
          "anyway. A reward that fits can still pay mostly for sign-ups you would have had.")
    print("- Whether users value the unit. The noticeability floor is a default set just under the smallest referral "
          "reward Dropbox ran (12.5%), not a measured threshold. Test the reward on real users.")
    print("- Fraud beyond one person faking for their own account. A market in fake referrals existed for Dropbox's "
          "storage, which could not be cashed out; a cap and an install requirement limited what it could earn.")
    print("- Costs other than the unit itself, such as support load or the effect on upgrades of users who would have "
          "paid. The paid-plan ceiling is a proxy for the second.")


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
