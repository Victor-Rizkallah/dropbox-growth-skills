#!/usr/bin/env python3
"""Does a free plan pay, and does a partner bonus pay? Standard library only (Python 3.8+).

Two subcommands. Every figure is per free sign-up unless stated.

MODEL
-----
A cohort curve CSV, one row per month since sign-up, months 1, 2, 3 ... in order:

    month,active_share,cumulative_paid,usage,observed_users
    1,0.62,0.004,0.45,48000
    2,0.49,0.006,0.70,46000
    ...

  month            1, 2, 3 ... with no gaps
  active_share     share of the sign-up cohort still active on the free plan that month
                   (fraction 0.62 or percentage 62%)
  cumulative_paid  optional. Share of the cohort that has converted to paid by that month.
                   Leave the column out and pass --conversion (rate by the horizon) instead;
                   conversions are then spread evenly over the horizon.
  usage            optional. Average units (GB, credits, seats, minutes) held or used by an
                   active free user that month. With --unit-cost it sets the serving cost.
  observed_users   optional. How many sign-ups the month's figures were measured on. With it
                   the script checks that the conversion figure rests on enough conversions.

    python free_plan_model.py model curve.csv --unit-cost 0.02 --support-cost 0.03 \\
        --arpu 6 --gross-margin 0.75 --paid-churn 0.03 --referrals 0.02 --cac 45

PARTNER
-------
A time-limited bonus allowance handed out through a partner (device maker, bank, telco).
All inputs are flags:

    python free_plan_model.py partner --activations 40000 --bonus 45 --bonus-months 24 \\
        --start-usage 1.5 --usage-growth 0.35 --unit-cost 0.02 --free-limit 5 \\
        --paid-price 6 --gross-margin 0.75 --conversion-at-expiry 0.04

Usage in month 1 is --start-usage, growing by --usage-growth each month after. Optional
--monthly-dropoff is the share of activated users who stop using the product each month
(default 0, which makes the serving cost an upper bound).

Rates are fractions (0.35) or carry a percent sign ("35%"). A bare 35 is refused.
Numbers use a full stop for decimals and no thousands separators.
"""
import argparse
import csv
import io
import math
import sys

MODEL_VERDICTS = (
    "pays on conversion alone",
    "pays only as an acquisition channel",
    "does not pay",
    "too close to call",
    "cannot tell yet",
)
PARTNER_VERDICTS = (
    "pays back",
    "does not pay back",
    "only a cost: expiry is invisible",
    "too close to call",
)
MIN_CONVERSIONS = 10       # a measured conversion rate needs at least this many conversions behind it
MIN_OBSERVED = 200         # and at least this many sign-ups observed to that month
CLOSE_FLIP = 0.10          # a verdict that flips when one input moves 10% is too close to call
SENS = 0.25                # sensitivity table moves each input 25% down and up


def fail(msg):
    print(msg, file=sys.stderr)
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

def parse_number(text, name, allow_negative=False):
    s = str(text).strip()
    if s == "":
        fail(f"{name} is blank; a number is needed.")
    if "," in s:
        fail(f"{name} is '{s}'. Use a full stop for decimals and no thousands separators (1.5, 12000).")
    try:
        x = float(s)
    except ValueError:
        fail(f"{name} is '{s}', which is not a number.")
    if math.isnan(x) or math.isinf(x):
        fail(f"{name} is '{s}'; it must be a finite number.")
    if x < 0 and not allow_negative:
        fail(f"{name} is {s}; it cannot be negative.")
    return x


def parse_rate(text, name):
    s = str(text).strip()
    pct = s.endswith("%")
    x = parse_number(s[:-1] if pct else s, name)
    if pct:
        x /= 100.0
    elif x > 1:
        fail(f"{name} is {s}. Give a rate as a fraction (0.35) or with a percent sign (35%), not as a bare {s}.")
    if x > 1:
        fail(f"{name} is {s}; a rate cannot exceed 100%.")
    return x


def load_csv(path, required, optional):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            raw = f.read()
    except FileNotFoundError:
        fail(f"File not found: {path}.")
    except IsADirectoryError:
        fail(f"{path} is a folder, not a CSV file.")
    except UnicodeDecodeError:
        fail(f"{path} is not UTF-8 text. Save it as a UTF-8 CSV.")
    except OSError as e:
        fail(f"Cannot read {path}: {e.strerror or e}.")
    if not raw.strip():
        fail(f"{path} is empty. Expected a header row with: {', '.join(required)}.")
    rows = list(csv.reader(io.StringIO(raw)))
    rows = [r for r in rows if any(c.strip() for c in r)]
    header = [h.strip().lower() for h in rows[0]]
    if len(header) == 1 and ";" in header[0]:
        fail(f"{path} looks semicolon-delimited. Save it as a comma-separated CSV with full stops for decimals.")
    if len(header) == 1 and "\t" in header[0]:
        fail(f"{path} looks tab-delimited. Save it as a comma-separated CSV.")
    seen = set()
    for h in header:
        if h in seen:
            fail(f"Column '{h}' appears twice in the header of {path}.")
        seen.add(h)
    missing = [c for c in required if c not in header]
    if missing:
        fail(f"{path} has no column '{missing[0]}'. Found: {', '.join(header)}.")
    unknown = [h for h in header if h not in required and h not in optional]
    if unknown:
        fail(f"{path} has a column this script does not use: '{unknown[0]}'. Expected only: "
             f"{', '.join(list(required) + list(optional))}.")
    out = []
    for i, r in enumerate(rows[1:], start=2):
        if len(r) != len(header):
            hint = " A decimal comma such as 1,5 splits one value into two cells." if len(r) > len(header) else ""
            fail(f"Row {i} of {path} has {len(r)} cells; the header has {len(header)}.{hint}")
        out.append((i, {h: c.strip() for h, c in zip(header, r)}))
    if not out:
        fail(f"{path} has a header but no data rows.")
    return header, out


def money(x, cur):
    sign = "-" if x < 0 else ""
    a = abs(x)
    body = f"{a:,.2f}" if a < 1000 else f"{a:,.0f}"
    return f"{sign}{cur + ' ' if cur else ''}{body}"


def pct(x, d=1):
    return f"{x * 100:.{d}f}%"


# ---------------------------------------------------------------- model mode

class Inputs:
    pass


def read_curve(a):
    header, rows = load_csv(a.curve, ["month", "active_share"],
                            ["cumulative_paid", "usage", "observed_users"])
    has_paid = "cumulative_paid" in header
    has_usage = "usage" in header
    has_obs = "observed_users" in header
    months, active, paid, usage, obs = [], [], [], [], []
    for i, r in rows:
        m = parse_number(r["month"], f"Row {i} month")
        if m != int(m):
            fail(f"Row {i}: month is {r['month']}; months are whole numbers 1, 2, 3 ...")
        months.append(int(m))
        active.append(parse_rate(r["active_share"], f"Row {i} active_share"))
        if has_paid:
            paid.append(parse_rate(r["cumulative_paid"], f"Row {i} cumulative_paid"))
        if has_usage:
            usage.append(parse_number(r["usage"], f"Row {i} usage"))
        if has_obs:
            n = parse_number(r["observed_users"], f"Row {i} observed_users")
            if n != int(n):
                fail(f"Row {i}: observed_users is {r['observed_users']}; it must be a whole number.")
            obs.append(int(n))
    if len(set(months)) != len(months):
        dup = sorted({m for m in months if months.count(m) > 1})[0]
        fail(f"Month {dup} appears more than once in {a.curve}.")
    if months != list(range(1, len(months) + 1)):
        fail(f"Months in {a.curve} must run 1, 2, 3 ... with no gaps or reordering; found {months[:6]}...")
    if has_paid:
        for k in range(1, len(paid)):
            if paid[k] < paid[k - 1] - 1e-12:
                fail(f"cumulative_paid falls from {paid[k-1]:g} in month {k} to {paid[k]:g} in month {k+1}. "
                     "It is cumulative, so it cannot fall.")
    if has_obs:
        for k in range(1, len(obs)):
            if obs[k] > obs[k - 1]:
                fail(f"observed_users rises from {obs[k-1]:,} in month {k} to {obs[k]:,} in month {k+1}. It counts "
                     "sign-ups in cohorts old enough to reach that month, so it can only stay level or fall.")
    return months, active, (paid if has_paid else None), (usage if has_usage else None), (obs if has_obs else None)


def build_inputs(a):
    p = Inputs()
    cur = a.currency.strip()
    months, active, paid, usage, obs = read_curve(a)
    H = len(months)
    if a.horizon is not None:
        h = parse_number(a.horizon, "--horizon")
        if h != int(h) or h < 1:
            fail("--horizon must be a whole number of months, at least 1.")
        if h > H:
            fail(f"--horizon is {int(h)} but the curve stops at month {H}. Extend the curve or shorten the horizon; "
                 "the script does not extrapolate.")
        H = int(h)
    p.H = H
    p.active = active[:H]
    p.usage = usage[:H] if usage else None
    p.obs = obs[:H] if obs else None
    if paid is not None and a.conversion is not None:
        fail("Give conversion either in the cumulative_paid column or with --conversion, not both.")
    if paid is None and a.conversion is None:
        fail("No conversion given. Add a cumulative_paid column to the curve or pass --conversion.")
    if paid is not None:
        p.paid = paid[:H]
        p.conv_source = "curve"
    else:
        c = parse_rate(a.conversion, "--conversion")
        p.paid = [c * (m + 1) / H for m in range(H)]
        p.conv_source = "flag"
    for m in range(H):
        if p.active[m] + p.paid[m] > 1 + 1e-9:
            fail(f"Month {m+1}: active_share ({p.active[m]:g}) plus cumulative_paid ({p.paid[m]:g}) exceeds 1. "
                 "active_share should count only users still on the free plan.")
    # costs
    if p.usage is not None:
        if a.unit_cost is None:
            fail("The curve has a usage column, so --unit-cost (cost per unit per month) is needed.")
        if a.serve_cost is not None:
            fail("Give either usage with --unit-cost or a flat --serve-cost, not both.")
        p.unit_cost = parse_number(a.unit_cost, "--unit-cost")
        p.serve_flat = None
    else:
        if a.serve_cost is None:
            fail("Give --serve-cost (monthly cost of serving one active free user), or a usage column with --unit-cost.")
        if a.unit_cost is not None:
            fail("--unit-cost needs a usage column in the curve. Use --serve-cost for a flat monthly cost.")
        p.serve_flat = parse_number(a.serve_cost, "--serve-cost")
        p.unit_cost = None
    p.support = parse_number(a.support_cost, "--support-cost")
    p.free_limit = parse_number(a.free_limit, "--free-limit") if a.free_limit is not None else None
    if p.free_limit is not None and p.usage is None:
        fail("--free-limit needs a usage column in the curve, to see when usage reaches it.")
    if p.free_limit is not None and p.free_limit == 0:
        fail("--free-limit is 0; with no free allowance there is no free plan to model.")
    p.dormant_cost = parse_number(a.dormant_cost, "--dormant-cost") if a.dormant_cost is not None else None
    p.arpu = parse_number(a.arpu, "--arpu")
    if p.arpu == 0:
        fail("--arpu is 0. With no paid revenue the free plan cannot pay; check the input.")
    p.margin = parse_rate(a.gross_margin, "--gross-margin")
    p.churn = parse_rate(a.paid_churn, "--paid-churn")
    p.refer = parse_number(a.referrals, "--referrals")
    if p.refer > 1:
        fail(f"--referrals is {a.referrals}: more than one sign-up per active free user per month. "
             "Check the unit (sign-ups brought per active free user per month).")
    p.cac = parse_number(a.cac, "--cac")
    p.signup_value = parse_number(a.signup_value, "--signup-value") if a.signup_value is not None else p.cac
    if a.close_after is not None:
        n = parse_number(a.close_after, "--close-after")
        if n != int(n) or n < 1:
            fail("--close-after must be a whole number of inactive months, at least 1.")
        p.close_after, p.close_given = int(n), True
    else:
        p.close_after, p.close_given = 12, False
    p.cur = cur
    return p


def serve_cost(p, m, scale_cost=1.0):
    if p.usage is not None:
        u = p.usage[m]
        if p.free_limit is not None:
            u = min(u, p.free_limit)
        return u * p.unit_cost * scale_cost
    return p.serve_flat * scale_cost


def run_model(p, conv_scale=1.0, cost_scale=1.0, support_scale=1.0, active_scale=1.0, arpu_scale=1.0,
              margin_scale=1.0, churn_scale=1.0, refer_scale=1.0, value_scale=1.0, close_after=None):
    """Return a dict of per-sign-up results. close_after=None keeps every dormant account."""
    H = p.H
    margin = min(1.0, p.margin * margin_scale)
    churn = min(1.0, p.churn * churn_scale)
    paid = [min(1.0, x * conv_scale) for x in p.paid]
    active = [max(0.0, min(1.0 - paid[m], p.active[m] * active_scale)) for m in range(H)]
    dormant = [max(0.0, 1.0 - active[m] - paid[m]) for m in range(H)]
    free_cost, paid_profit, signups, saving, dormant_cost = [], [], [], [], []
    alive = 0.0
    # Dormant accounts are tracked by the month they went quiet: a dormant account goes on holding what an
    # active user held in that month, not what today's active users hold. When the dormant share falls
    # (people come back or convert), the most recently dormant leave first.
    cohorts = []            # [month went dormant, share of sign-ups]
    prev_dormant = 0.0
    for m in range(H):
        sc = serve_cost(p, m, cost_scale)
        delta = dormant[m] - prev_dormant
        prev_dormant = dormant[m]
        if delta > 0:
            cohorts.append([m, delta])
        while delta < -1e-15 and cohorts:
            take = min(cohorts[-1][1], -delta)
            cohorts[-1][1] -= take
            delta += take
            if cohorts[-1][1] <= 1e-15:
                cohorts.pop()

        def dc(j):
            return p.dormant_cost * cost_scale if p.dormant_cost is not None else serve_cost(p, j, cost_scale)
        all_cost = sum(amt * dc(j) for j, amt in cohorts)
        kept_cost = all_cost
        if close_after is not None:
            kept_cost = sum(amt * dc(j) for j, amt in cohorts if m - j < close_after)
        saving.append(all_cost - kept_cost)
        dormant_cost.append(kept_cost)
        free_cost.append(active[m] * (sc + p.support * support_scale) + kept_cost)
        new = paid[m] - (paid[m - 1] if m else 0.0)
        alive = alive * (1.0 - churn) + new
        paid_profit.append(alive * p.arpu * arpu_scale * margin)
        signups.append(active[m] * p.refer * refer_scale)
    D = sum(paid_profit) - sum(free_cost)
    k = sum(signups)
    S = p.signup_value * value_scale
    V = D + k * S
    cum, payback, in_deficit = 0.0, None, False
    for m in range(H):
        cum += paid_profit[m] - free_cost[m]
        if cum < 0:
            in_deficit, payback = True, None
        elif in_deficit and payback is None:
            payback = m + 1
    return {"D": D, "V": V, "k": k, "S": S, "free_cost": sum(free_cost), "paid_profit": sum(paid_profit),
            "saving": sum(saving), "payback": payback, "in_deficit": in_deficit,
            "active_months": sum(active), "dormant_end": dormant[-1], "conv_H": paid[-1],
            "free_cost_m": free_cost, "paid_m": paid_profit, "dormant_cost": sum(dormant_cost),
            "alive_end": alive, "churn": churn}


def breakeven_conversion(p, key, close_after):
    """Cumulative conversion by the horizon at which result[key] = 0, by bisection on the curve's scale."""
    base = p.paid[-1]
    if base <= 0:
        return None, "the curve has no conversions to scale"
    hi_s = min((1.0 - p.active[m]) / p.paid[m] for m in range(p.H) if p.paid[m] > 0)
    hi_s = min(hi_s, 1.0 / base)
    if run_model(p, conv_scale=0.0, close_after=close_after)[key] >= 0:
        return 0.0, "pays even with no conversions"
    if run_model(p, conv_scale=hi_s, close_after=close_after)[key] < 0:
        return None, f"does not pay even at {pct(base * hi_s)} conversion, the most the curve allows"
    lo, hi = 0.0, hi_s
    for _ in range(80):
        mid = (lo + hi) / 2
        if run_model(p, conv_scale=mid, close_after=close_after)[key] >= 0:
            hi = mid
        else:
            lo = mid
    return base * hi, None


def wilson(x, n, z=1.959964):
    ph = x / n
    den = 1 + z * z / n
    c = (ph + z * z / (2 * n)) / den
    h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return max(0.0, c - h), min(1.0, c + h)


def model_verdict(D, V):
    if D >= 0:
        return MODEL_VERDICTS[0]
    if V >= 0:
        return MODEL_VERDICTS[1]
    return MODEL_VERDICTS[2]


def join_labels(xs):
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]


def sensitivity_sentence(swings, flips):
    """swings: (swing, label) pairs, largest first. flips: labels whose 25% move changes the verdict."""
    top = swings[0][0]
    if top == 0:
        return "No single input moves the answer."
    # inputs that enter the result as a product (price and margin, say) swing by exactly the same amount
    lead = [lab for s, lab in swings if abs(s - top) <= 1e-7 * abs(top)]
    if len(lead) == 1:
        out = f"The answer depends most on **{lead[0]}**."
    else:
        out = (f"No single input leads: **{join_labels(lead)}** move the answer by the same amount, more than any "
               "other input.")
    if flips:
        out += (f" A {int(SENS * 100)}% move in {join_labels(flips)} changes the verdict; measure "
                f"{'that' if len(flips) == 1 else 'those'} before anything else.")
    else:
        out += f" No {int(SENS * 100)}% move in any one input changes the verdict: it holds across those moves."
    return out


def cmd_model(a):
    p = build_inputs(a)
    cur = p.cur
    ca = p.close_after if p.close_given else None
    r = run_model(p, close_after=ca)
    base_verdict = model_verdict(r["D"], r["V"])

    # sensitivity: each input 25% down and up, and the 10% flip check
    knobs = [
        ("conversion to paid", "conv_scale"),
        ("serving cost" if p.usage is None else "cost per unit", "cost_scale"),
        ("support cost per active free user", "support_scale"),
        ("share of free users still active", "active_scale"),
        ("paid revenue per user", "arpu_scale"),
        ("gross margin on paid", "margin_scale"),
        ("paid churn", "churn_scale"),
        ("sign-ups brought per active free user", "refer_scale"),
        ("value of a brought sign-up", "value_scale"),
    ]
    # the verdict "pays on conversion alone" rests on the direct value; the others on the value incl. sign-ups
    key = "D" if base_verdict == MODEL_VERDICTS[0] else "V"
    sens, flips10 = [], []
    for label, kw in knobs:
        lo = run_model(p, close_after=ca, **{kw: 1 - SENS})
        hi = run_model(p, close_after=ca, **{kw: 1 + SENS})
        lo10 = run_model(p, close_after=ca, **{kw: 1 - CLOSE_FLIP})
        hi10 = run_model(p, close_after=ca, **{kw: 1 + CLOSE_FLIP})
        swing = abs(hi[key] - lo[key])
        vlo, vhi = model_verdict(lo["D"], lo["V"]), model_verdict(hi["D"], hi["V"])
        sens.append((swing, label, lo, hi, vlo, vhi))
        for t in (lo10, hi10):
            if model_verdict(t["D"], t["V"]) != base_verdict:
                flips10.append(label)
                break
    sens.sort(key=lambda s: -s[0])

    # sample check on a measured conversion rate
    sample_note, interval, verdict, reasons = None, None, base_verdict, []
    if p.obs is not None:
        n = p.obs[-1]
        x = round(n * p.paid[-1])
        if n < MIN_OBSERVED or x < MIN_CONVERSIONS:
            need = math.ceil(MIN_CONVERSIONS / p.paid[-1]) if p.paid[-1] > 0 else None
            sample_note = (f"Too small to read: the month-{p.H} conversion of {pct(p.paid[-1], 2)} rests on "
                           f"{x} conversion(s) among {n:,} sign-ups. At least {MIN_CONVERSIONS} conversions and "
                           f"{MIN_OBSERVED} sign-ups observed to month {p.H} are needed"
                           + (f", about {max(need, MIN_OBSERVED):,} sign-ups at this rate." if need else "."))
            verdict = MODEL_VERDICTS[4]
            reasons.append("the measured conversion rate rests on too few conversions")
        else:
            lo_c, hi_c = wilson(x, n)
            s_lo, s_hi = lo_c / p.paid[-1], hi_c / p.paid[-1]
            r_lo = run_model(p, conv_scale=s_lo, close_after=ca)
            r_hi = run_model(p, conv_scale=s_hi, close_after=ca)
            interval = (lo_c, hi_c, r_lo, r_hi, x, n)
            if model_verdict(r_lo["D"], r_lo["V"]) != model_verdict(r_hi["D"], r_hi["V"]):
                verdict = MODEL_VERDICTS[3]
                reasons.append("the verdict changes within the 95% interval of the measured conversion rate")
    if verdict != MODEL_VERDICTS[4] and flips10:
        verdict = MODEL_VERDICTS[3]
        reasons.append("a 10% move in " + ", ".join(sorted(set(flips10))) + " changes it")

    # ---------------- print
    print("# Free plan model\n")
    print(f"Horizon: {p.H} months from sign-up. All money figures are per free sign-up unless stated"
          + (f", in {cur}." if cur else "."))
    print()
    print(f"## Verdict: {verdict}\n")
    if verdict == MODEL_VERDICTS[4]:
        print(f"Base-case reading if the inputs were trusted: {base_verdict}. Not reported as the verdict because "
              + "; ".join(reasons) + ".\n")
    elif verdict == MODEL_VERDICTS[3]:
        print(f"Base case reads \"{base_verdict}\", but " + "; and ".join(reasons) + ".\n")
    else:
        expl = {
            MODEL_VERDICTS[0]: "Gross profit from users who convert covers the cost of serving every free sign-up.",
            MODEL_VERDICTS[1]: ("Conversion alone does not cover the free base. The plan comes out ahead only when "
                                "each sign-up a free user brings is credited at what you would otherwise pay for it. "
                                "That holds only if you would really buy those sign-ups at that price."),
            MODEL_VERDICTS[2]: "Even with credit for the sign-ups free users bring, the free base costs more than it returns.",
        }[verdict]
        print(expl + "\n")
    if r["D"] < 0 <= r["V"] and p.signup_value > r["paid_profit"]:
        capped = r["D"] + r["k"] * r["D"]
        print(f"Read with care: a brought sign-up is credited at {money(p.signup_value, cur)}, more than a sign-up "
              f"earns through conversion ({money(r['paid_profit'], cur)}) and far more than it is worth after its "
              f"own free cost ({money(r['D'], cur)}). Credited at that net figure instead, the value is "
              f"{money(capped, cur)} and the reading would be \"{model_verdict(r['D'], capped)}\". The channel "
              "reading holds only if you would really pay the credited price for these sign-ups.\n")

    # value beyond the horizon: shown beside the verdict, never folded into it
    alive, c = r["alive_end"], p.churn
    gp_month = alive * p.arpu * p.margin
    free_month = r["free_cost_m"][-1]
    if c > 0:
        life = (1.0 - c) / c
        paid_tail, free_tail = gp_month * life, free_month * life
        d2, v2 = r["D"] + paid_tail - free_tail, r["V"] + paid_tail - free_tail
        after = model_verdict(d2, v2)
        print(f"Beyond month {p.H}, which the verdict does not count: the {pct(alive, 2)} of sign-ups still paying "
              f"would bring about {money(paid_tail, cur)} more gross profit per sign-up ({life:.1f} further paid "
              f"months on average at {pct(c)} churn), against a free-cost tail of about {money(free_tail, cur)} "
              f"(the month-{p.H} free cost of {money(free_month, cur)} held for the same {life:.1f} months, a rough "
              "figure). " + ("Counting both would not change the reading." if after == base_verdict else
                              f"Counting both would point to \"{after}\" (direct value {money(d2, cur)}), so the "
                              "verdict depends on the horizon. Both tails are extrapolated, not measured: extend the "
                              "cohort curve before relying on either reading.")
              + " The free-cost tail is stopped at the paid lifetime for want of a better end (free accounts that "
              "are never closed cost for longer), and conversions after month " + str(p.H) + " are not counted at "
              "all.\n")
    else:
        print(f"Beyond month {p.H}, which the verdict does not count: paid churn is 0, so the {pct(alive, 2)} of "
              "sign-ups still paying would earn without end. Give a realistic --paid-churn to size that tail.\n")

    print("## Main numbers\n")
    print("| Measure | Value |")
    print("|---|---|")
    print(f"| Cost of a free sign-up over {p.H} months (active serving, support, dormant accounts) | {money(r['free_cost'], cur)} |")
    dshare = r["dormant_cost"] / r["free_cost"] if r["free_cost"] > 0 else 0.0
    dsrc = ("--dormant-cost" if p.dormant_cost is not None else
            "default: a dormant account goes on holding what an active user held in the month it went quiet")
    print(f"| of which dormant accounts ({dsrc}) | {money(r['dormant_cost'], cur)} ({pct(dshare, 0)}) |")
    print(f"| Gross profit from conversions over {p.H} months | {money(r['paid_profit'], cur)} |")
    print(f"| Direct value of a free sign-up (conversion profit minus free cost) | {money(r['D'], cur)} |")
    print(f"| Sign-ups brought per free sign-up over {p.H} months | {r['k']:.3f} |")
    print(f"| Credit per brought sign-up | {money(r['S'], cur)} ({'--signup-value' if a.signup_value is not None else 'replacement cost, --cac'}) |")
    print(f"| Value of a free sign-up including the sign-ups it brings | {money(r['V'], cur)} |")
    print(f"| Conversion to paid by month {p.H} | {pct(p.paid[-1], 2)} ({'from the curve' if p.conv_source == 'curve' else 'from --conversion, spread evenly'}) |")
    be0, why0 = breakeven_conversion(p, "D", ca)
    be1, why1 = breakeven_conversion(p, "V", ca)
    print(f"| Break-even conversion by month {p.H}, on conversion alone | {why0 if why0 else pct(be0, 2)} |")
    print(f"| Break-even conversion by month {p.H}, with credit for brought sign-ups | {why1 if why1 else pct(be1, 2)} |")
    if not r["in_deficit"]:
        pb = "never in deficit"
    elif r["payback"] is None:
        pb = f"not within {p.H} months"
    else:
        pb = f"month {r['payback']}"
    print(f"| Months to payback for a cohort (cash only: conversion profit against free cost) | {pb} |")
    print(f"| Per 1,000 sign-ups: direct value / value incl. brought sign-ups | {money(r['D'] * 1000, cur)} / {money(r['V'] * 1000, cur)} |")
    print()

    if interval:
        lo_c, hi_c, r_lo, r_hi, x, n = interval
        print(f"Measured conversion by month {p.H}: {x} of {n:,} sign-ups, 95% interval (Wilson) {pct(lo_c, 2)} to "
              f"{pct(hi_c, 2)}. Value including brought sign-ups across that interval: {money(r_lo['V'], cur)} to "
              f"{money(r_hi['V'], cur)}.\n")
    elif sample_note:
        print(sample_note + "\n")
    else:
        print("The conversion rate was entered, not measured on a stated number of users, so it carries no interval. "
              "Add an observed_users column to check it.\n")

    if p.signup_value > 0 and p.signup_value > r["paid_profit"] and not (r["D"] < 0 <= r["V"]):
        print(f"Warning: the credit per brought sign-up ({money(p.signup_value, cur)}) is more than a sign-up earns "
              f"through conversion ({money(r['paid_profit'], cur)}). You would not pay that price for a sign-up, so the "
              "credit overstates what a brought sign-up is worth. Rerun with --signup-value set to what you would "
              "really pay.\n")
    if r["k"] < 1 and r["D"] != 0:
        print(f"Cross-check: if every brought sign-up behaves like the first, one sign-up and everything it brings "
              f"within the horizon is worth about {money(r['D'] / (1 - r['k']), cur)} (direct value / (1 - sign-ups "
              f"brought)). A negative figure here means extra sign-ups add to the loss.\n")

    print("## Closing dormant accounts\n")
    keep = run_model(p, close_after=None)
    closed = run_model(p, close_after=p.close_after)
    save = keep["free_cost"] - closed["free_cost"]
    rule = f"after {p.close_after} inactive months" + ("" if p.close_given else " (placeholder: Dropbox's rule was about a year; pass --close-after)")
    print(f"- Closing accounts {rule} saves {money(save, cur)} per sign-up over {p.H} months "
          f"({money(save * 1000, cur)} per 1,000 sign-ups).")
    if p.close_given:
        print("- The main numbers above already include this closure.")
    else:
        print("- The main numbers above keep every dormant account.")
    print(f"- Dormant accounts at month {p.H}: {pct(r['dormant_end'])} of the cohort.")
    if p.dormant_cost is None:
        print(f"- By default a dormant account goes on costing what an active user's serving cost in the month it "
              f"went quiet (it keeps what it held then), without support. That puts {money(r['dormant_cost'], cur)} "
              f"of the {money(r['free_cost'], cur)} cost per sign-up ({pct(dshare, 0)}) on dormant accounts. It is "
              "right for a unit that is held (storage, seats, projects); for a unit used up each month (minutes, "
              "credits, messages) a dormant account costs nothing, so pass --dormant-cost 0.")
    print("- The saving ignores dormant users who would have come back or converted later. Warn before closing, "
          "as Dropbox did, and keep the window long enough that returning users are rare.\n")

    if p.free_limit is not None:
        print("## Free limit\n")
        hit = next((m + 1 for m in range(p.H) if p.usage[m] >= p.free_limit), None)
        if hit is None:
            print(f"- The average active free user never reaches the free limit of {p.free_limit:g} units within "
                  f"{p.H} months (month {p.H} average: {p.usage[-1]:g}). Normal use does not grow into the limit, so "
                  "the limit gives few users a reason to upgrade.")
        elif hit == 1:
            print(f"- The average active free user is at or over the limit of {p.free_limit:g} units in month 1. "
                  "Users meet the wall before they have built a habit; the limit is probably too low.")
        else:
            print(f"- The average active free user reaches the limit of {p.free_limit:g} units in month {hit}. "
                  "Averages hide the spread: check what share of users is over the limit each month.")
        print("- This reading assumes usage accumulates (files kept, projects added). For a unit that resets each "
              "month (minutes, credits, messages) it does not apply: set the limit from monthly usage of users who "
              "later paid against those who did not.")
        print()

    print("## Sensitivity\n")
    measure = "direct value" if key == "D" else "value including brought sign-ups"
    print(f"Each input moved {int(SENS*100)}% down and up, one at a time, per free sign-up. Ranked by the swing in "
          f"{measure}, the figure this verdict rests on.\n")
    print("| Input | Direct value -25% / +25% | Value incl. sign-ups -25% / +25% | Verdict at -25% | Verdict at +25% |")
    print("|---|---|---|---|---|")
    for swing, label, lo, hi, dlo, dhi in sens:
        print(f"| {label} | {money(lo['D'], cur)} / {money(hi['D'], cur)} | {money(lo['V'], cur)} / "
              f"{money(hi['V'], cur)} | {dlo} | {dhi} |")
    flips25 = [label for _, label, _, _, vlo, vhi in sens if vlo != base_verdict or vhi != base_verdict]
    print("\n" + sensitivity_sentence([(s[0], s[1]) for s in sens], flips25) + "\n")

    print("## Assumptions in this run\n")
    if p.conv_source == "flag":
        print(f"- Conversion entered as one rate ({pct(p.paid[-1], 2)} by month {p.H}), spread evenly over the months.")
    if p.obs is None:
        print("- No observed_users column: conversion and activity are treated as known, with no interval.")
    if p.support == 0:
        print("- Support cost per active free user is zero.")
    if a.signup_value is None:
        print("- A brought sign-up is credited at --cac, the cost of acquiring one another way.")
    print("- Paid users who cancel leave; they are not added back to the free base.")
    print("- Sign-ups brought by paid users are not counted, only those brought by active free users.")
    print(f"- Revenue and free cost after month {p.H} are not counted in the verdict, so long-lived paid users are "
          "undervalued; the line under the verdict sizes both tails.\n")

    print("## What this does not show\n")
    print("- Whether the free plan causes the conversions. Users who would have paid anyway are counted here too; "
          "only a holdout or a price test shows the effect of the free plan itself.")
    print("- The value of free users who are not counted as referrers but still spread the product (shared links, "
          "shared folders seen by non-users).")
    print("- How costs change at scale (volume discounts, moving to your own infrastructure).")
    print("- Whether the curve will hold for future cohorts. It is measured on past ones.")


# ---------------------------------------------------------------- partner mode

def partner_calc(q, growth_s=1.0, start_s=1.0, cost_s=1.0, conv_s=1.0, price_s=1.0, margin_s=1.0,
                 churn_s=1.0, fee_s=1.0, drop_s=1.0):
    T = q.months
    cap = q.limit + q.bonus
    drop = min(1.0, q.drop * drop_s)
    total, extra = 0.0, 0.0
    for t in range(1, T + 1):
        u = min(q.start * start_s + q.growth * growth_s * (t - 1), cap)   # month 1 is the start usage
        still = (1.0 - drop) ** (t - 1)   # share of activated users still using it in month t
        total += still * u * q.unit_cost * cost_s
        extra += still * max(0.0, u - q.limit) * q.unit_cost * cost_s
    cost = total + q.fee * fee_s
    churn = min(1.0, q.churn * churn_s)
    margin = min(1.0, q.margin * margin_s)
    months_paid = sum((1.0 - churn) ** m for m in range(q.value_months))
    value_conv = q.price * price_s * margin * months_paid
    conv = min(1.0, q.conv * conv_s)
    at_expiry = q.start * start_s + q.growth * growth_s * (T - 1)
    over = at_expiry > q.limit
    credited = conv if over else 0.0   # an invisible expiry causes no conversions
    net = credited * value_conv - cost
    be = cost / value_conv if value_conv > 0 else None
    return {"cost": cost, "serve": total, "extra": extra, "value_conv": value_conv, "conv": conv,
            "at_expiry": at_expiry, "over": over, "net": net, "be": be}


def partner_verdict(r):
    if not r["over"]:
        return PARTNER_VERDICTS[2]
    return PARTNER_VERDICTS[0] if r["net"] >= 0 else PARTNER_VERDICTS[1]


def cmd_partner(a):
    q = Inputs()
    cur = a.currency.strip()
    acts = parse_number(a.activations, "--activations")
    if acts != int(acts) or acts < 1:
        fail("--activations must be a whole number of activated users, at least 1.")
    q.acts = int(acts)
    q.bonus = parse_number(a.bonus, "--bonus")
    if q.bonus == 0:
        fail("--bonus is 0; there is no bonus to model.")
    m = parse_number(a.bonus_months, "--bonus-months")
    if m != int(m) or m < 1:
        fail("--bonus-months must be a whole number of months, at least 1.")
    q.months = int(m)
    q.start = parse_number(a.start_usage, "--start-usage")
    q.growth = parse_number(a.usage_growth, "--usage-growth")
    q.unit_cost = parse_number(a.unit_cost, "--unit-cost")
    q.limit = parse_number(a.free_limit, "--free-limit")
    if q.limit == 0:
        fail("--free-limit is 0; with no free allowance there is no free plan for the bonus to sit on top of.")
    if q.start > q.limit + q.bonus:
        fail(f"--start-usage is {q.start:g}, above the free limit plus bonus ({q.limit + q.bonus:g}); a user cannot "
             "hold more than the allowance in their first month.")
    q.drop = parse_rate(a.monthly_dropoff, "--monthly-dropoff")
    if q.drop == 1:
        fail("--monthly-dropoff is 100%: every activated user would stop after the first month; give the share "
             "who stop each month, such as 0.05.")
    q.price = parse_number(a.paid_price, "--paid-price")
    if q.price == 0:
        fail("--paid-price is 0, so no conversion can pay for the bonus.")
    q.margin = parse_rate(a.gross_margin, "--gross-margin")
    if q.margin == 0:
        fail("--gross-margin is 0, so no conversion can pay for the bonus.")
    q.conv = parse_rate(a.conversion_at_expiry, "--conversion-at-expiry")
    q.churn = parse_rate(a.paid_churn, "--paid-churn")
    vm = parse_number(a.value_months, "--value-months")
    if vm != int(vm) or vm < 1:
        fail("--value-months must be a whole number of months, at least 1.")
    q.value_months = int(vm)
    q.fee = parse_number(a.partner_fee, "--partner-fee")

    r = partner_calc(q)
    verdict = partner_verdict(r)
    knobs = [("usage growth per month", "growth_s"), ("usage at activation", "start_s"), ("cost per unit-month", "cost_s"),
             ("conversion at expiry", "conv_s"), ("paid price", "price_s"), ("gross margin", "margin_s"),
             ("paid churn", "churn_s"), ("partner fee per activation", "fee_s")]
    if q.drop > 0:
        knobs.append(("monthly drop-off of activated users", "drop_s"))
    sens, flips = [], []
    for label, kw in knobs:
        lo, hi = partner_calc(q, **{kw: 1 - SENS}), partner_calc(q, **{kw: 1 + SENS})
        sens.append((abs(hi["net"] - lo["net"]), label, lo, hi))
        for t in (partner_calc(q, **{kw: 1 - CLOSE_FLIP}), partner_calc(q, **{kw: 1 + CLOSE_FLIP})):
            if partner_verdict(t) != verdict:
                flips.append(label)
                break
    sens.sort(key=lambda s: -s[0])
    shown = verdict
    if flips and verdict != PARTNER_VERDICTS[2]:
        shown = PARTNER_VERDICTS[3]

    print("# Partner bonus model\n")
    print(f"{q.acts:,} activated users get {q.bonus:g} extra units on top of the free limit of {q.limit:g}, "
          f"for {q.months} months." + (f" Money in {cur}." if cur else ""))
    print()
    print(f"## Verdict: {shown}\n")
    if shown == PARTNER_VERDICTS[2]:
        print(f"Usage at expiry is {r['at_expiry']:g} units, under the free limit of {q.limit:g}. When the bonus ends "
              "nothing happens to these users, so there is no moment that prompts an upgrade. Any conversions at "
              "expiry assumed here would be ordinary free-plan conversions, not caused by the offer.\n")
    elif shown == PARTNER_VERDICTS[3]:
        print(f"Base case reads \"{verdict}\", but a 10% move in {', '.join(flips)} changes it.\n")
    print("| Measure | Value |")
    print("|---|---|")
    print(f"| Serving cost per activated user over the bonus period | {money(r['serve'], cur)} |")
    print(f"| of which usage above the free limit (the bonus itself) | {money(r['extra'], cur)} |")
    print(f"| Partner fee per activation | {money(q.fee, cur)} |")
    print(f"| Cost per activated user | {money(r['cost'], cur)} |")
    print(f"| Usage at expiry vs free limit | {r['at_expiry']:g} vs {q.limit:g} ({'over: expiry is felt' if r['over'] else 'under: expiry is invisible'}) |")
    print(f"| Gross profit from one conversion over {q.value_months} paid months | {money(r['value_conv'], cur)} |")
    if not r["over"]:
        be_txt = "none: expiry is invisible, so no conversion is caused by it"
    elif r["be"] is not None and r["be"] <= 1:
        be_txt = pct(r["be"], 2)
    else:
        be_txt = "above 100%: cannot break even"
    print(f"| Conversion at expiry needed to break even | {be_txt} |")
    print(f"| Conversion at expiry assumed | {pct(q.conv, 2)}{'' if r['over'] else ' (not credited: expiry is invisible)'} |")
    print(f"| Net per activated user | {money(r['net'], cur)} |")
    print(f"| Net for {q.acts:,} activations | {money(r['net'] * q.acts, cur)} |")
    print()
    print("## Sensitivity\n")
    print("Each input moved 25% down and up, one at a time. Net is per activated user.\n")
    print("| Input | Net at -25% | Net at +25% | Swing | Verdict at -25% | Verdict at +25% |")
    print("|---|---|---|---|---|---|")
    for swing, label, lo, hi in sens:
        print(f"| {label} | {money(lo['net'], cur)} | {money(hi['net'], cur)} | {money(swing, cur)} | "
              f"{partner_verdict(lo)} | {partner_verdict(hi)} |")
    pflips = [label for _, label, lo, hi in sens if partner_verdict(lo) != verdict or partner_verdict(hi) != verdict]
    print("\n" + sensitivity_sentence([(s[0], s[1]) for s in sens], pflips) + "\n")
    print("## Assumptions in this run\n")
    print("- Every activated user's usage grows by the same amount each month, starting at --start-usage in month "
          "1; a real spread means some users pass the limit and others never do.")
    if q.drop == 0:
        print("- Serving cost assumes every activated user stays active for the whole bonus period, so it is an "
              "upper bound; pass --monthly-dropoff to lower it.")
    else:
        print(f"- {pct(q.drop)} of activated users stop using the product each month and cost nothing after that; "
              "conversion at expiry is still a share of all activated users.")
    print("- Activated users would not have signed up without the offer, so their whole serving cost is charged to it.")
    print("- Users who do not convert at expiry fall back to the free plan; their later cost is not counted.")
    print(f"- A conversion is worth {q.value_months} months of gross profit, reduced by paid churn.")
    if q.fee == 0:
        print("- No partner fee per activation.")
    print()
    print("## What this does not show\n")
    print("- How many device owners will activate. Count activations as completions of your activation step, "
          "not as installs or shipped devices.")
    print("- Whether users who convert at expiry would have converted anyway.")
    print("- The partner's own terms (minimums, exclusivity, carriers or channels that opt out).")


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(
        description="Free plan economics: does a free plan pay, and does a partner bonus pay? "
                    "Rates are fractions (0.35) or percentages with a sign (35%).",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    sub = ap.add_subparsers(dest="cmd")

    m = sub.add_parser("model", help="cost, value and break-even conversion of a free sign-up")
    m.add_argument("curve", help="CSV: month, active_share, and optionally cumulative_paid, usage, observed_users")
    m.add_argument("--serve-cost", help="monthly cost of serving one active free user (use instead of usage x --unit-cost)")
    m.add_argument("--unit-cost", help="cost per unit per month, with a usage column (e.g. per GB-month)")
    m.add_argument("--support-cost", default="0", help="monthly support cost per active free user (default 0)")
    m.add_argument("--dormant-cost", help="monthly cost of a dormant account (default: the active serving cost in the month it went quiet, without "
                   "support, right for storage; pass 0 for a unit used up each month, such as minutes)")
    m.add_argument("--conversion", help="cumulative conversion to paid by the horizon, when the curve has no cumulative_paid column")
    m.add_argument("--horizon", help="months to model (default: every month in the curve)")
    m.add_argument("--arpu", required=True, help="paid revenue per paying user per month")
    m.add_argument("--gross-margin", required=True, help="gross margin on paid revenue, e.g. 0.75")
    m.add_argument("--paid-churn", required=True, help="monthly churn of paying users, e.g. 0.03")
    m.add_argument("--referrals", default="0", help="sign-ups each active free user brings per month (default 0)")
    m.add_argument("--cac", default="0", help="what a sign-up would otherwise cost to acquire (default 0)")
    m.add_argument("--signup-value", help="credit per brought sign-up if not --cac")
    m.add_argument("--close-after", help="close free accounts after this many inactive months (default: keep all; saving shown for 12)")
    m.add_argument("--free-limit", help="free allowance in the same units as the usage column")
    m.add_argument("--currency", default="", help="prefix code for money, e.g. EUR (default none)")

    p = sub.add_parser("partner", help="a time-limited bonus allowance given through a partner")
    p.add_argument("--activations", required=True, help="expected activated users from the partner")
    p.add_argument("--bonus", required=True, help="extra allowance on top of the free limit, in units")
    p.add_argument("--bonus-months", required=True, help="how long the bonus lasts, in months")
    p.add_argument("--start-usage", required=True, help="units a user holds in their first month")
    p.add_argument("--usage-growth", required=True, help="units added per user per month")
    p.add_argument("--unit-cost", required=True, help="cost per unit per month")
    p.add_argument("--free-limit", required=True, help="the normal free allowance, in units")
    p.add_argument("--paid-price", required=True, help="paid plan price per month")
    p.add_argument("--gross-margin", required=True, help="gross margin on paid revenue")
    p.add_argument("--conversion-at-expiry", required=True, help="share of activated users who pay when the bonus ends")
    p.add_argument("--paid-churn", default="0.03", help="monthly churn of converted users (default 0.03)")
    p.add_argument("--value-months", default="12", help="paid months counted per conversion (default 12)")
    p.add_argument("--partner-fee", default="0", help="amount paid to the partner per activation (default 0)")
    p.add_argument("--monthly-dropoff", default="0", help="share of activated users who stop using the product "
                   "each month and cost nothing after (default 0: everyone stays, an upper bound on cost)")
    p.add_argument("--currency", default="", help="prefix code for money, e.g. EUR (default none)")

    a = ap.parse_args()
    if a.cmd == "model":
        cmd_model(a)
    elif a.cmd == "partner":
        cmd_partner(a)
    else:
        fail("Give a subcommand: model (a cohort curve) or partner (a bonus offer). Run with --help to see the "
             "options.")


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
