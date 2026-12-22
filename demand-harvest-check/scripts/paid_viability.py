#!/usr/bin/env python3
"""Can paid search (or any pay-per-click channel) pay back, and is there demand to harvest?

Standard library only (Python 3.8+). Output is Markdown.

ECONOMICS
---------
    python paid_viability.py --cpc 14 --click-signup 0.06 --signup-paid 0.08 \
        --price 79 --period month --margin 0.85 --churn 0.03 --currency USD

  --cpc            cost per click (optional when --keywords is given: then the
                   volume-weighted cost per click of solution and category terms)
  --click-signup   share of clicks that sign up (0.06 or 6%)
  --signup-paid    share of sign-ups that become paying customers
      or, instead of the two rates, counts from a real test:
  --clicks --signups --payers
  --spend          total spend of that test, with --clicks: cost per click is
                   then spend / clicks (use instead of --cpc)
  --price          price per period; --period month (default) or year
  --margin         gross margin (0.85 or 85%)
  --paid-months    expected months a paying customer stays, or
  --churn          monthly churn of paying customers (0.03 or 3%)
  --currency       code printed before money, such as EUR (default none)

Rates are fractions (0.06) or percentages with the sign (6%). A bare 6 is
refused, because it is ambiguous.

HARVEST OR CREATE
-----------------
    python paid_viability.py ... --keywords keywords.csv --market-size 400000

keywords.csv, one row per keyword:

    keyword,type,monthly_searches,cpc
    plate reader data sync,solution,90,9.40

type is one of: problem, solution, category, competitor, brand.
--market-size is the number of potential buyers you state for your market.
"""
import argparse
import csv
import math
import sys

TYPES = ("problem", "solution", "category", "competitor", "brand")
V_FIRST = "pays back within the first year"
V_SLOW = "pays back, but only after the first year"
V_NO = "does not pay back"
V_UNK = "cannot tell yet"
VERDICTS = (V_FIRST, V_SLOW, V_NO, V_UNK)
H_YES = "demand to harvest"
H_THIN = "thin demand: mostly creation"
H_NONE = "no searchable demand: create it first"
H_UNK = "cannot tell"
HARVEST_VERDICTS = (H_YES, H_THIN, H_NONE, H_UNK)
MIN_EVENTS = 10       # successes needed before a measured rate is read
MIN_HARVEST_TERMS = 5  # solution + category terms needed for the harvest read
CHURN_HORIZON = 120    # months counted when retention is given as churn
Z95 = 1.959964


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

def parse_number(text, name, lo=0.0, allow_zero=True, integer=False, where=""):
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


ZERO_RATE = {
    "--click-signup": "--click-signup is 0: no clicks sign up, so there is no cost per sign-up or per paying "
                      "customer to compute and nothing can pay back.",
    "--signup-paid": "--signup-paid is 0: no sign-ups pay, so the cost per paying customer is unbounded and "
                     "nothing can pay back.",
    "--margin": "--margin is 0: nothing is earned per customer, so nothing can pay back.",
    "--churn": "--churn is 0: customers who never leave make the lifetime unbounded; give --paid-months instead.",
    "--click-share": "--click-share is 0: no searches would be won as clicks, so there is no volume ceiling to "
                     "show; give the share you expect, such as 0.03.",
}


def parse_rate(text, name):
    s = (text or "").strip()
    if s.endswith("%"):
        x = parse_number(s[:-1], name) / 100.0
    else:
        x = parse_number(s, name)
        if x > 1:
            fail(f"{name} is {s}, outside 0 to 1. Give a fraction (0.06) or a percentage with the sign (6%).")
    if x > 1:
        fail(f"{name} is {s}; a rate cannot exceed 100%.")
    if x == 0:
        fail(ZERO_RATE.get(name, f"{name} is 0; it must be greater than zero."))
    return x


def plural(n, one, many):
    return f"{n:,.0f} {one if n == 1 else many}"


def load_keywords(path):
    req = ["keyword", "type", "monthly_searches", "cpc"]
    try:
        f = open(path, newline="", encoding="utf-8-sig")
    except OSError as e:
        fail(f"Cannot read {path}: {e.strerror or e}.")
    with f:
        text = f.read()
    if not text.strip():
        fail(f"{path} is empty. Expected a header row with: {', '.join(req)}.")
    lines = text.splitlines()
    if ";" in lines[0] and "," not in lines[0]:
        fail(f"{path} is separated by semicolons. Save it as a comma-separated CSV.")
    if "\t" in lines[0] and "," not in lines[0]:
        fail(f"{path} is separated by tabs. Save it as a comma-separated CSV.")
    rd = csv.reader(lines)
    head = [(c or "").strip().lower() for c in next(rd)]
    miss = [c for c in req if c not in head]
    if miss:
        fail(f"{path} is missing column {', '.join(miss)}. Found: {', '.join(head)}.")
    out, seen = [], {}
    for ln, cells in enumerate(rd, 2):
        if not any((c or "").strip() for c in cells):
            continue
        if len(cells) != len(head):
            fail(f"Line {ln} of {path} has {len(cells)} cells; the header has {len(head)}. "
                 "Check for a missing value or an unquoted comma.")
        r = {h: (c or "").strip() for h, c in zip(head, cells)}
        w = f"Line {ln}: "
        kw = r["keyword"]
        if not kw:
            fail(f"{w}keyword is blank.")
        key = " ".join(kw.lower().split())
        if key in seen:
            fail(f"{w}keyword '{kw}' already appears on line {seen[key]}.")
        seen[key] = ln
        t = r["type"].lower()
        if t not in TYPES:
            fail(f"{w}type is '{r['type']}'; expected one of {', '.join(TYPES)}. The script does not guess.")
        vol = parse_number(r["monthly_searches"], "monthly_searches", integer=True, where=w)
        cpc = parse_number(r["cpc"], "cpc", where=w)
        out.append(dict(kw=kw, type=t, vol=vol, cpc=cpc))
    if not out:
        fail(f"{path} has a header but no data rows.")
    return out


# ---------------------------------------------------------------- economics

class Econ:
    def __init__(self, cpc, r1, r2, price, period, margin, months=None, churn=None):
        self.cpc, self.r1, self.r2 = cpc, r1, r2
        self.price, self.period, self.margin = price, period, margin
        self.months, self.churn = months, churn
        self.step = 1 if period == "month" else 12

    def survival(self, t):
        if self.churn is not None:
            return (1 - self.churn) ** t
        if self.step == 1:
            return max(0.0, min(1.0, self.months - t))
        return 1.0 if t < self.months else 0.0

    def horizon(self):
        return CHURN_HORIZON if self.churn is not None else math.ceil(self.months)

    def payments(self):
        t = 0
        while t < self.horizon():
            yield t, self.price * self.survival(t)
            t += self.step

    def cost_signup(self):
        return self.cpc / self.r1

    def cpa(self):
        return self.cpc / (self.r1 * self.r2)

    def rev_y1(self):
        return sum(v for t, v in self.payments() if t < 12)

    def gp_y1(self):
        return self.rev_y1() * self.margin

    def gp_life(self):
        return sum(v for _, v in self.payments()) * self.margin

    def payback_month(self):
        c, cpa = 0.0, self.cpa()
        for t, v in self.payments():
            c += v * self.margin
            if c >= cpa - 1e-9:
                return t + 1
        return None

    def verdict(self):
        pb = self.payback_month()
        if pb is None:
            return V_NO
        return V_FIRST if pb <= 12 else V_SLOW

    def ratio(self):
        return self.gp_life() / self.cpa()

    def with_(self, **kw):
        d = dict(cpc=self.cpc, r1=self.r1, r2=self.r2, price=self.price, period=self.period,
                 margin=self.margin, months=self.months, churn=self.churn)
        d.update(kw)
        return Econ(**d)


def wilson(k, n, z=Z95):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(1e-9, c - h), min(1.0, c + h)


def ends(e, clicks, sign, pay, k=1.0):
    """The economics at the low and high ends of the 95% intervals of both measured rates, with every count
    scaled by k (same rates)."""
    l1, h1 = wilson(sign * k, clicks * k)
    l2, h2 = wilson(pay * k, sign * k)
    return (l1, l2, e.with_(r1=l1, r2=l2)), (h1, h2, e.with_(r1=h1, r2=h2))


SETTLE = {"more": None}   # clicks still to buy before the verdict settles, when the script says so


def pays(e):
    return e.verdict() != V_NO


def settle_multiplier(e, clicks, sign, pay, cap=1000.0):
    """Smallest multiplier of the current counts, at the same rates, at which both interval ends fall on the
    same side of break-even. None if it would take more than cap times the data."""
    def split(k):
        lo, hi = ends(e, clicks, sign, pay, k)
        return pays(lo[2]) != pays(hi[2])
    k = 1.0
    while split(k):
        if k >= cap:
            return None
        k = min(cap, k * 1.25)
    lo, hi = max(1.0, k / 1.25), k
    for _ in range(40):
        mid = (lo + hi) / 2
        if split(mid):
            lo = mid
        else:
            hi = mid
    return hi


def money(cur, x):
    return f"{cur} {x:,.2f}".strip()


def pct(x, d=1):
    return f"{100 * x:.{d}f}%"


def bisect(f, lo, hi, n=80):
    """f(lo) and f(hi) on opposite sides of zero; returns the root."""
    flo = f(lo)
    for _ in range(n):
        mid = (lo + hi) / 2
        if (f(mid) >= 0) == (flo >= 0):
            lo, flo = mid, f(mid)
        else:
            hi = mid
    return (lo + hi) / 2


def breakeven_table(e, cur):
    """Value each input needs, others fixed, for lifetime gross profit to equal cost per paying customer.
    Rows: (name, now as text, needed as text, relative change or None, reachable)."""
    r = e.ratio()
    rows = [("Cost per click", money(cur, e.cpc), money(cur, e.cpc * r), r - 1, True)]
    for name, v in (("Click to sign-up", e.r1), ("Sign-up to paid", e.r2), ("Gross margin", e.margin)):
        need = v / r
        rows.append((name, pct(v), pct(need) + ("" if need <= 1 else " (impossible)"), need / v - 1, need <= 1))
    rows.append(("Price per " + e.period, money(cur, e.price), money(cur, e.price / r), 1 / r - 1, True))
    if e.churn is not None:
        f = lambda c: e.with_(churn=c).ratio() - 1
        if f(1e-6) < 0:
            rows.append(("Monthly churn", pct(e.churn), "no churn level is enough", None, False))
        elif f(0.999) > 0:
            rows.append(("Monthly churn", pct(e.churn), "pays back at any churn", None, False))
        else:
            c = bisect(f, 1e-6, 0.999)
            rows.append(("Monthly churn", pct(e.churn), pct(c), c / e.churn - 1, True))
    else:
        f = lambda m: e.with_(months=m).ratio() - 1
        if f(600) < 0:
            rows.append(("Paid months", f"{e.months:g}", "more than 600", None, False))
        else:
            m = bisect(f, 0.01, 600)
            rows.append(("Paid months", f"{e.months:g}", f"{m:.1f}", m / e.months - 1, True))
    return rows


def run_econ(a, cpc, cpc_note, cur):
    if a.period not in ("month", "year"):
        fail(f"--period is '{a.period}'; use month or year.")
    price = parse_number(a.price, "--price", allow_zero=False)
    margin = parse_rate(a.margin, "--margin")
    if (a.paid_months is None) == (a.churn is None):
        fail("Give exactly one of --paid-months or --churn.")
    months = parse_number(a.paid_months, "--paid-months", allow_zero=False) if a.paid_months is not None else None
    churn = parse_rate(a.churn, "--churn") if a.churn is not None else None
    if months is not None and months > 600:
        fail("--paid-months is above 600 (50 years). Use a realistic figure or --churn.")

    counts = [x is not None for x in (a.clicks, a.signups, a.payers)]
    rates = [x is not None for x in (a.click_signup, a.signup_paid)]
    measured = None
    if any(counts):
        if not all(counts):
            fail("Give all three of --clicks, --signups and --payers, or use the two rates instead.")
        if any(rates):
            fail("Give either the two rates or the three counts, not both.")
        clicks = parse_number(a.clicks, "--clicks", integer=True, allow_zero=False)
        sign = parse_number(a.signups, "--signups", integer=True)
        pay = parse_number(a.payers, "--payers", integer=True)
        if sign > clicks:
            fail(f"--signups ({sign:.0f}) is more than --clicks ({clicks:.0f}).")
        if pay > sign:
            fail(f"--payers ({pay:.0f}) is more than --signups ({sign:.0f}).")
        if sign == 0:
            fail("--signups is 0: no sign-ups from this traffic, so no cost per sign-up can be computed. "
                 "The channel has not produced a customer yet.")
        if pay == 0:
            up = wilson(0, sign)[1]
            floor = cpc / ((sign / clicks) * up)
            life = Econ(cpc, 1.0, 1.0, price, a.period, margin, months, churn).gp_life()
            tail = ("already more than the lifetime gross profit of " if floor > life else
                    "against a lifetime gross profit of ")
            fail(f"--payers is 0, so no verdict can be given: 0 paying customers from "
                 f"{plural(sign, 'sign-up', 'sign-ups')} puts sign-up to paid at no more than {pct(up)} (95% upper "
                 f"bound), which means a cost per paying customer of at least {money(cur, floor)}, "
                 f"{tail}{money(cur, life)} per paying customer.")
        r1, r2 = sign / clicks, pay / sign
        measured = (clicks, sign, pay)
    else:
        if not all(rates):
            fail("Give --click-signup and --signup-paid (or the counts --clicks, --signups, --payers).")
        r1 = parse_rate(a.click_signup, "--click-signup")
        r2 = parse_rate(a.signup_paid, "--signup-paid")

    e = Econ(cpc, r1, r2, price, a.period, margin, months, churn)
    verdict = e.verdict()
    reasons = []
    small_warning = None
    if measured:
        clicks, sign, pay = measured
        small = []
        if sign < MIN_EVENTS:
            small.append(f"click to sign-up rests on {plural(sign, 'sign-up', 'sign-ups')}")
        if pay < MIN_EVENTS:
            small.append(f"sign-up to paid rests on {plural(pay, 'paying customer', 'paying customers')}")
        if small:
            verdict = V_UNK
            need = math.ceil(MIN_EVENTS / (r1 * r2))
            SETTLE["more"] = max(0, need - clicks) or None
            reasons.append("Too small to read: " + "; ".join(small) + f". Each rate needs at least {MIN_EVENTS} "
                           f"events. At the current rates that means about {need:,} clicks in all "
                           f"({money(cur, need * cpc)} of spend) for {MIN_EVENTS} paying customers.")
            small_warning = (f"{plural(sign, 'sign-up', 'sign-ups')} and "
                             f"{plural(pay, 'paying customer', 'paying customers')}")
        else:
            (l1, l2, e_lo), (h1, h2, e_hi) = ends(e, clicks, sign, pay)
            lo_v, hi_v = e_lo.verdict(), e_hi.verdict()
            if pays(e_lo) != pays(e_hi):
                verdict = V_UNK
                reasons.append(f"The measured rates are uncertain enough to give both answers: at the low ends of "
                               f"their 95% intervals ({pct(l1)} and {pct(l2)}) it {lo_v}; at the high ends "
                               f"({pct(h1)} and {pct(h2)}) it {hi_v}. Taking both low ends together is a little "
                               "more cautious than a single 95% interval.")
                k = None if abs(e.ratio() - 1) < 0.05 else settle_multiplier(e, clicks, sign, pay)
                if k is None:
                    reasons.append(f"The measured rates put lifetime gross profit at {e.ratio():.2f} times the cost "
                                   "per paying customer, too close to break-even for more data to settle it "
                                   "cheaply. The decision turns on the other inputs: price, margin, retention and "
                                   "the cost per click you can get.")
                else:
                    total = math.ceil(clicks * k * 1.01)
                    SETTLE["more"] = total - clicks
                    reasons.append(f"To settle it, buy more data: at the same rates, about {total:,} clicks in all "
                                   f"({total - clicks:,.0f} more, about {money(cur, (total - clicks) * cpc)} more "
                                   "spend) would put both ends of the intervals on the same side of break-even. "
                                   "Check that against the volume ceiling below, if a keyword export was read: "
                                   "where few people search, those clicks may not exist to buy.")
            elif lo_v != hi_v:
                reasons.append(f"Both ends of the 95% intervals pay back, but at different times: month "
                               f"{e_lo.payback_month()} at the low ends ({pct(l1)} and {pct(l2)}) and month "
                               f"{e_hi.payback_month()} at the high ends ({pct(h1)} and {pct(h2)}). The verdict "
                               "uses the measured rates.")

    print("# Paid channel viability\n")
    print(f"**Verdict: {verdict}.**" + ("" if measured else " (On assumed rates. Measure them before spending at "
                                         "scale.)") + "\n")
    for r_ in reasons:
        print(r_ + "\n")
    print("## Inputs\n")
    print(f"- Cost per click: {money(cur, cpc)}{cpc_note}")
    if measured:
        clicks, sign, pay = measured
        print(f"- Click to sign-up: {pct(r1)} ({sign:,.0f} of {plural(clicks, 'click', 'clicks')}, measured)")
        print(f"- Sign-up to paid: {pct(r2)} ({pay:,.0f} of {plural(sign, 'sign-up', 'sign-ups')}, measured)")
    else:
        print(f"- Click to sign-up: {pct(r1)} (assumed)")
        print(f"- Sign-up to paid: {pct(r2)} (assumed)")
    print(f"- Price: {money(cur, price)} per {a.period}, gross margin {pct(margin, 0)}")
    if churn is not None:
        print(f"- Retention: {pct(churn)} monthly churn of paying customers (lifetime counted over "
              f"{CHURN_HORIZON} months)")
    else:
        print(f"- Retention: {months:g} paid months on average")
    if a.period == "year":
        print("- Annual plans are paid up front: a customer pays at month 1, then again at month 13 if still "
              "there.")

    print("\n## Cost and return per customer\n")
    pb = e.payback_month()
    one_year_price = price * (12 if a.period == "month" else 1)
    pt = ""
    if small_warning:
        print(f"**Warning: these are point values from {small_warning}. Do not quote them as results.**\n")
        pt = f" (point value from {small_warning}, not a result)"
    print("| Measure | Value |")
    print("|---|---|")
    print(f"| Cost per sign-up (denominator: sign-ups, free or paid) | {money(cur, e.cost_signup())} |")
    print(f"| Cost per paying customer (denominator: customers who pay at least once) | {money(cur, e.cpa())} |")
    print(f"| First-year revenue per paying customer | {money(cur, e.rev_y1())} |")
    print(f"| First-year gross profit per paying customer | {money(cur, e.gp_y1())} |")
    print(f"| Lifetime gross profit per paying customer | {money(cur, e.gp_life())} |")
    print(f"| Cost per paying customer / first-year revenue | {e.cpa() / e.rev_y1():.2f} |")
    print(f"| Cost per paying customer / first-year gross profit | {e.cpa() / e.gp_y1():.2f} |")
    print(f"| Lifetime gross profit / cost per paying customer | {e.ratio():.2f}{pt} |")
    print(f"| Payback | {'month ' + str(pb) if pb else 'never'}{pt} |")
    print(f"| Break-even cost per click, over the lifetime | {money(cur, e.cpc * e.ratio())} |")
    print(f"| Break-even cost per click, within the first year | {money(cur, e.gp_y1() * r1 * r2)} |")

    print("\n## Against Dropbox's 2009 result\n")
    print("Dropbox, early 2009 (Houston's 2010 slide): cost per acquisition of USD 233 to 388 for a USD 99 a year "
          "product. That is 2.35 to 3.9 times one year of price, by our arithmetic. The slide never said whether "
          "an acquisition was a sign-up, a trial or a paying customer.")
    print(f"\nYours on the same basis: cost per paying customer is {e.cpa() / one_year_price:.2f} times one year "
          f"of list price ({money(cur, one_year_price)}), and cost per sign-up is "
          f"{e.cost_signup() / one_year_price:.2f} times. Compare like with like: name the denominator.")

    print("\n## Sensitivity\n")
    print("Value each input would need, with the others unchanged, for lifetime gross profit to equal the cost "
          "per paying customer.\n")
    print("| Input | Now | Break-even value | Change needed |")
    print("|---|---|---|---|")
    bt = breakeven_table(e, cur)
    for name, now, need, chg, ok in bt:
        ctext = "n/a" if chg is None else (f"{chg:+.0%}" if ok else f"{chg:+.0%} (not reachable)")
        print(f"| {name} | {now} | {need} | {ctext} |")
    usable = [(abs(c), n) for n, _, _, c, ok in bt if c is not None and ok]
    if usable:
        best = min(usable)
        # A tie means the same change to floating-point precision (inputs that move the answer in exact
        # proportion), not merely the same rounded percentage.
        names = [n for c, n in usable if abs(c - best[0]) < 1e-6]
        size = f"{best[0]:.1%}" if best[0] < 0.1 else f"{best[0]:.0%}"
        side = "flip it to paying back" if e.ratio() < 1 else "flip it to not paying back"
        if len(names) == 1:
            print(f"\nThe verdict is most sensitive to **{names[0]}**: a change of {size} would {side}. Cost per "
                  "click and the two rates move the answer in exact proportion, so whichever of them you have "
                  "measured least is the real risk.")
        else:
            listed = ", ".join(names[:-1]) + " and " + names[-1]
            print(f"\nNo single input stands out: {listed} each move the answer in exact proportion, so a change "
                  f"of {size} in any one of them would {side}; whichever of them you have measured least is the "
                  "real risk.")

    print("\nLifetime gross profit divided by cost per paying customer (1.00 or more pays back), with cost per "
          "click and sign-up to paid scaled:\n")
    cm = (0.5, 0.75, 1.0, 1.25, 1.5)
    r2m = sorted({min(1.0, r2 * m) for m in (0.5, 0.75, 1.0, 1.5, 2.0)})
    print("| Cost per click | " + " | ".join(f"paid {pct(x)}" for x in r2m) + " |")
    print("|---|" + "---|" * len(r2m))
    for m in cm:
        cells = []
        for y in r2m:
            v = e.with_(cpc=cpc * m, r2=y).ratio()
            b = "**" if (m == 1.0 and y == r2) else ""
            cells.append(f"{b}{v:.2f}{b}")
        print(f"| {money(cur, cpc * m)} | " + " | ".join(cells) + " |")
    return e


# ---------------------------------------------------------------- harvest

def run_harvest(kws, market, cur, click_share, hi, lo, econ):
    print("\n# Harvest or create\n")
    by = {t: [k for k in kws if k["type"] == t] for t in TYPES}
    print("| Type | Keywords | Monthly searches | Volume-weighted cost per click | Largest terms |")
    print("|---|---|---|---|---|")
    for t in TYPES:
        ks = by[t]
        v = sum(k["vol"] for k in ks)
        w = (sum(k["vol"] * k["cpc"] for k in ks) / v) if v else None
        top = ", ".join(f"{k['kw']} ({k['vol']:,.0f})" for k in sorted(ks, key=lambda k: -k["vol"])[:3])
        print(f"| {t} | {len(ks)} | {v:,.0f} | {money(cur, w) if w is not None else 'n/a'} | {top or 'none'} |")

    harvest = by["solution"] + by["category"]
    hv = sum(k["vol"] for k in harvest)
    pv = sum(k["vol"] for k in by["problem"])
    cv = sum(k["vol"] for k in by["competitor"])
    bv = sum(k["vol"] for k in by["brand"])
    n_h = len(harvest)
    if n_h < MIN_HARVEST_TERMS:
        verdict = H_UNK
        why = (f"Too small to read: only {plural(n_h, 'solution or category term', 'solution and category terms')}. "
               f"List at least {MIN_HARVEST_TERMS}, "
               "including the plain words a buyer would type for this kind of product.")
    elif market is None:
        verdict = H_UNK
        why = "No --market-size given, so the volume cannot be set against the market."
    else:
        share = hv / market
        verdict = H_YES if share >= hi else H_THIN if share >= lo else H_NONE
        why = (f"Solution and category terms get {hv:,.0f} searches a month against a stated market of "
               f"{market:,.0f}: {pct(share, 2)} a month. Cut-offs: {pct(hi, 2)} or more is demand to harvest, "
               f"under {pct(lo, 2)} is none.")
    print(f"\n**Harvest verdict: {verdict}.** {why}\n")

    notes = []
    if hv > 0 and pv >= 3 * hv:
        notes.append(f"Problem terms ({pv:,.0f}) are {pv / hv:.1f} times solution and category terms. People feel "
                     "the problem but are not looking for a product. That is the Dropbox pattern: search can only "
                     "harvest the thin slice already looking, so demand has to be created another way.")
    elif hv == 0 and pv > 0:
        notes.append("Problem terms have volume but nobody searches for a solution. Search cannot harvest what "
                     "nobody is looking for.")
    if cv > hv and cv > 0:
        notes.append(f"Competitor terms ({cv:,.0f}) outweigh solution and category terms. Someone else is creating "
                     "the market: the LogMeIn pattern in Sean Ellis's account, where paid search worked by "
                     "harvesting demand a competitor's advertising had built. Check the ad platform's rules on "
                     "competitor trademarks before bidding on them.")
    if bv > 0:
        notes.append(f"Brand terms ({bv:,.0f}) measure awareness you already have. Paying for them mostly buys "
                     "visitors who were coming anyway; do not count them as new demand.")
    for n in notes:
        print(f"- {n}")

    if hv > 0 and econ is not None:
        print("\n## Volume ceiling\n")
        print("If you won this share of solution and category searches as clicks, at the rates above:\n")
        print("| Share of searches clicked | Clicks a month | Spend a month | Paying customers a month |")
        print("|---|---|---|---|")
        for s in (click_share / 2, click_share, click_share * 2):
            clicks = hv * s
            print(f"| {pct(s)} | {clicks:,.0f} | {money(cur, clicks * econ.cpc)} | "
                  f"{clicks * econ.r1 * econ.r2:,.1f} |")
        print(f"\nThe middle row uses --click-share {click_share:g}, an assumption. Even a channel that pays "
              "back is capped by how many people search.")
        if SETTLE["more"]:
            per_month = hv * click_share
            months = SETTLE["more"] / per_month if per_month > 0 else float("inf")
            if verdict == H_NONE or months > 12:
                span = f"about {months / 12:,.0f} years" if months >= 24 else f"about {months:,.0f} months"
                print(f"\nThe {SETTLE['more']:,.0f} more clicks the viability verdict asks for would take {span} "
                      f"to buy at the middle row ({per_month:,.0f} clicks a month). That test is not worth running: "
                      "the searches are not there. Treat the harvest verdict as the answer and create demand "
                      "another way.")
            else:
                print(f"\nThe {SETTLE['more']:,.0f} more clicks the viability verdict asks for would take about "
                      f"{max(1, math.ceil(months))} month{'s' if math.ceil(months) > 1 else ''} to buy at the middle "
                      f"row ({per_month:,.0f} clicks a month).")


# ---------------------------------------------------------------- main

def main():
    p = argparse.ArgumentParser(
        description="Paid channel viability (cost per sign-up, cost per paying customer, payback, break-even "
                    "cost per click) and an optional harvest-or-create read from a keyword list.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    p.add_argument("--cpc", help="cost per click")
    p.add_argument("--click-signup", help="share of clicks that sign up (0.06 or 6%%)")
    p.add_argument("--signup-paid", help="share of sign-ups that become paying customers")
    p.add_argument("--clicks", help="clicks in a real test (with --signups and --payers)")
    p.add_argument("--signups", help="sign-ups from those clicks")
    p.add_argument("--payers", help="paying customers from those sign-ups")
    p.add_argument("--spend", help="total spend of that test, with --clicks; cost per click is spend / clicks "
                                   "(instead of --cpc)")
    p.add_argument("--price", required=True, help="price per period")
    p.add_argument("--period", default="month", help="month (default) or year")
    p.add_argument("--margin", required=True, help="gross margin (0.85 or 85%%)")
    p.add_argument("--paid-months", help="expected months a paying customer stays")
    p.add_argument("--churn", help="monthly churn of paying customers (0.03 or 3%%)")
    p.add_argument("--currency", default="", help="currency code printed before money, such as EUR")
    p.add_argument("--keywords", help="CSV of keyword,type,monthly_searches,cpc")
    p.add_argument("--market-size", help="number of potential buyers in the market you state")
    p.add_argument("--click-share", default="0.03", help="share of searches won as clicks, for the volume "
                                                          "ceiling (default 0.03)")
    p.add_argument("--harvest-high", default="0.01", help="monthly searches / market at or above which there is "
                                                           "demand to harvest (default 0.01)")
    p.add_argument("--harvest-low", default="0.001", help="below this there is no searchable demand "
                                                           "(default 0.001)")
    a = p.parse_args()
    cur = a.currency.strip().upper()
    if cur and (not cur.isalpha() or len(cur) > 4):
        fail(f"--currency is '{a.currency}'; give a code such as EUR or USD.")

    if a.market_size is not None and a.keywords is None:
        fail("--market-size is only used with --keywords, to set search volume against the market; add a keyword "
             "file or leave --market-size out.")
    kws = load_keywords(a.keywords) if a.keywords is not None else None
    market = parse_number(a.market_size, "--market-size", allow_zero=False) if a.market_size is not None else None
    cs = parse_rate(a.click_share, "--click-share")
    hi = parse_rate(a.harvest_high, "--harvest-high")
    lo = parse_rate(a.harvest_low, "--harvest-low")
    if lo >= hi:
        fail("--harvest-low must be below --harvest-high.")

    if a.spend is not None:
        if a.cpc is not None:
            fail("Give either --cpc or --spend, not both: with --spend the cost per click is spend divided by clicks.")
        if a.clicks is None:
            fail("--spend needs --clicks (with --signups and --payers), so the cost per click can be worked out.")
        spend = parse_number(a.spend, "--spend", allow_zero=False)
        clicks = parse_number(a.clicks, "--clicks", integer=True, allow_zero=False)
        cpc = spend / clicks
        note = f" ({money(cur, spend)} of spend over {plural(clicks, 'click', 'clicks')}, measured)"
    elif a.cpc is not None:
        cpc = parse_number(a.cpc, "--cpc", allow_zero=False)
        note = ""
    elif kws:
        hk = [k for k in kws if k["type"] in ("solution", "category")]
        v = sum(k["vol"] for k in hk)
        if v == 0:
            fail("No --cpc given and the keyword file has no solution or category searches to take one from.")
        cpc = sum(k["vol"] * k["cpc"] for k in hk) / v
        if cpc <= 0:
            fail("The solution and category terms all have a cost per click of 0. Give --cpc.")
        note = " (volume-weighted over solution and category terms in the keyword file)"
    else:
        fail("Give --cpc, or a --keywords file to take the cost per click from.")

    econ = run_econ(a, cpc, note, cur)
    if kws:
        run_harvest(kws, market, cur, cs, hi, lo, econ)

    print("\n## What this does not show\n")
    print("- The rates are for the landing page and offer they were measured on. Change the channel or the "
          "offer in a test, never both, or you cannot tell which one failed.")
    print("- Paid visitors can differ from organic ones. Dropbox's founders recalled the people searching for "
          "file sync software as demanding, technical customers unlike the mainstream they wanted.")
    print("- Lifetime figures are averages per paying customer and assume retention holds. Payback is on "
          "expected value, not cash for any one customer.")
    print("- It ignores the value of free users who never pay but bring others in. If the product spreads by "
          "use, cost per paying customer understates what paid traffic returns, and hiding the free plan "
          "from paid visitors cuts that off.")
    if kws:
        print("- Monthly searches are a planner's estimate, count searches rather than people, and include "
              "repeat searches. The harvest cut-offs are rules of thumb, not measurements.")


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
