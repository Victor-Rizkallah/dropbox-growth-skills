#!/usr/bin/env python3
"""Find organisations where several people already use the product, rank them for a team plan,
and size the revenue from moving their individual payers onto it. Standard library only (3.8+).

INPUT
-----
A CSV with one row per user account:

    user_id,domain,plan,last_active,shares_in_org,admin_signal,monthly_paid,activity
    u1001,northwind-labs.example,paid,2026-11-28,4,1,12,19
    u1002,gmail.com,free,2026-10-02,0,0,,3
    ...

  domain         required (or an email column, from which only the domain is kept and nothing
                 else is printed). Export the domain alone if you can: emails are not needed.
  plan           required. free, paid (an individual paid plan) or team (already on a team plan).
                 Other labels are refused; map yours with --free-labels, --paid-labels, --team-labels.
  last_active    required. Date in YYYY-MM-DD.
  user_id        optional but recommended: used to catch duplicates and to name the most active
                 user in a cluster without printing an email address.
  shares_in_org  optional. Number of items this user shared with others at the same domain.
  admin_signal   optional. 1/0 or yes/no: an admin-like action (invited colleagues in bulk, asked
                 about invoices, SSO, central billing, removing a leaver's access).
  monthly_paid   optional. What this user pays now per month. Otherwise --individual-price is used.
  activity       optional. Active days or sessions in the last 30 days, to pick the most active user.

    python team_clusters.py users.csv --team-seat-price 15 --individual-price 12

RANKING RULE (stated so two people get the same list)
------------------------------------------------------
Only organisations with at least --min-active active users (default 3, Dropbox's 2013 rule for
counting a company) are ranked. Score = active users + 2 x individual payers + active users who
share with a colleague + 2 if any admin-like signal. Ties go to the domain name, A to Z.

VERDICT
-------
"team plan has a base" needs at least 5 ranked organisations (MIN_RANKED). When more than 60% of
accounts are on personal mail domains (PERSONAL_MAX) the verdict is that this play does not fit.
Domains removed in the hand check go in --exclude; detected subdomains (eu.example.com under
example.com) are merged into the parent with --merge-subdomains. Country second-level domains
such as co.uk are never treated as a parent.
"""
import argparse
import csv
import datetime as dt
import io
import math
import re
import sys

PUBLIC_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "yahoo.co.uk", "yahoo.fr", "yahoo.de", "yahoo.es",
    "yahoo.it", "yahoo.co.jp", "yahoo.com.br", "yahoo.co.in", "ymail.com", "rocketmail.com",
    "hotmail.com", "hotmail.co.uk", "hotmail.fr", "hotmail.de", "hotmail.it", "hotmail.es",
    "outlook.com", "outlook.fr", "outlook.de", "live.com", "live.co.uk", "live.fr", "msn.com",
    "icloud.com", "me.com", "mac.com", "aol.com", "aim.com", "proton.me", "protonmail.com",
    "pm.me", "tutanota.com", "tuta.io", "fastmail.com", "fastmail.fm", "hey.com", "zoho.com",
    "zohomail.com", "mail.com", "email.com", "gmx.com", "gmx.net", "gmx.de", "gmx.at", "gmx.ch",
    "web.de", "t-online.de", "freenet.de", "orange.fr", "wanadoo.fr", "free.fr", "sfr.fr",
    "laposte.net", "libero.it", "virgilio.it", "tiscali.it", "alice.it", "btinternet.com",
    "virginmedia.com", "sky.com", "talktalk.net", "ntlworld.com", "comcast.net", "verizon.net",
    "att.net", "sbcglobal.net", "bellsouth.net", "cox.net", "charter.net", "earthlink.net",
    "shaw.ca", "rogers.com", "sympatico.ca", "bigpond.com", "optusnet.com.au", "xtra.co.nz",
    "mail.ru", "inbox.ru", "list.ru", "bk.ru", "yandex.ru", "yandex.com", "rambler.ru",
    "seznam.cz", "wp.pl", "o2.pl", "interia.pl", "onet.pl", "qq.com", "163.com", "126.com",
    "sina.com", "sohu.com", "yeah.net", "naver.com", "daum.net", "hanmail.net", "rediffmail.com",
    "uol.com.br", "bol.com.br", "terra.com.br", "telenet.be", "skynet.be", "ziggo.nl",
    "kpnmail.nl", "home.nl", "planet.nl", "bluewin.ch", "hispeed.ch", "telia.com", "online.no",
    "yahoo.ca", "hotmail.ca", "live.ca", "outlook.es", "outlook.it", "hotmail.nl", "live.nl",
    # privacy and relay services
    "posteo.de", "posteo.net", "mailbox.org", "tutanota.de", "tutamail.com", "tuta.com", "protonmail.ch",
    "startmail.com", "runbox.com", "riseup.net", "disroot.org", "duck.com", "privaterelay.appleid.com",
    # Germany, Austria, Switzerland
    "arcor.de", "online.de", "mail.de", "aol.de", "gmx.fr", "gmx.co.uk", "aon.at", "chello.at", "a1.net",
    "bluemail.ch", "sunrise.ch",
    # France, Italy, Spain, Portugal
    "aol.fr", "neuf.fr", "club-internet.fr", "aliceadsl.fr", "bbox.fr", "numericable.fr", "tin.it",
    "fastwebnet.it", "email.it", "inwind.it", "iol.it", "telefonica.net", "terra.es", "ya.com", "sapo.pt",
    # Benelux and the Nordics
    "xs4all.nl", "hetnet.nl", "casema.nl", "chello.nl", "upcmail.nl", "hotmail.be", "hotmail.se", "live.se",
    "hotmail.dk", "live.dk", "hotmail.no", "live.no", "suomi24.fi",
    # UK and Ireland
    "aol.co.uk", "blueyonder.co.uk", "tiscali.co.uk", "virgin.net", "eircom.net",
    # Central and Eastern Europe, Turkey, Israel
    "gazeta.pl", "op.pl", "vp.pl", "tlen.pl", "poczta.fm", "email.cz", "centrum.cz", "volny.cz", "atlas.cz",
    "post.cz", "azet.sk", "centrum.sk", "zoznam.sk", "freemail.hu", "citromail.hu", "ukr.net", "i.ua",
    "ya.ru", "yandex.ua", "yandex.by", "yandex.kz", "tut.by", "mynet.com", "walla.co.il", "walla.com",
    # Asia and Pacific
    "docomo.ne.jp", "ezweb.ne.jp", "softbank.ne.jp", "i.softbank.jp", "nifty.com", "biglobe.ne.jp",
    "ocn.ne.jp", "foxmail.com", "sina.cn", "139.com", "hinet.net", "netvigator.com", "nate.com",
    "yahoo.com.tw", "yahoo.com.hk", "yahoo.com.sg", "yahoo.com.au", "bigpond.net.au", "iinet.net.au",
    "tpg.com.au", "internode.on.net", "ozemail.com.au",
    # Americas
    "videotron.ca", "telus.net", "bell.net", "cogeco.ca", "juno.com", "netzero.net", "optonline.net",
    "windstream.net", "centurylink.net", "mindspring.com", "prodigy.net", "roadrunner.com",
    "yahoo.com.mx", "yahoo.com.ar", "hotmail.com.ar", "hotmail.com.br", "live.com.mx", "ig.com.br",
    "prodigy.net.mx",
}
EDU_PATTERNS = (
    re.compile(r"(^|\.)edu(\.|$)"),                    # .edu, and edu.xx second-level domains (unimelb.edu.au)
    re.compile(r"(^|\.)ac\.[a-z]{2}$"),                # ac.xx second-level domains (ox.ac.uk, univie.ac.at)
    re.compile(r"(^|\.)k12\.[a-z]{2}\.us$"),
    re.compile(r"(^|\.)sch\.[a-z]{2}$"),
    re.compile(r"(^|\.)(uni|tu|fh|hs|ph)-[^.]+\.(de|at|ch)$"),  # uni-heidelberg.de, tu-berlin.de, fh-aachen.de
    re.compile(r"(^|\.)univ-[^.]+\.fr$"),               # univ-lyon1.fr
    re.compile(r"(^|[.-])(universit|universidad|hochschule)"),  # names that say university or Hochschule
)
DOMAIN_RE = re.compile(r"^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$")
# second-level labels used under country codes (co.uk, com.au): never a parent organisation
SLD_LABELS = {"co", "com", "net", "org", "ac", "edu", "gov", "gob", "gouv", "ltd", "plc", "ne", "or", "go",
              "sch", "nhs", "mil", "nom", "info", "biz"}
DENSITY_MIN = 5      # sharing density is not shown below this many active users
MIN_RANKED = 5       # ranked organisations needed before the verdict is "team plan has a base"
PERSONAL_MAX = 0.6   # above this share of personal addresses, the play does not fit

TRACKS = (
    "outreach",
    "in-product prompt",
    "below threshold",
    "education track",
    "large organisation track",
    "existing team: expansion",
    "co-located, no shared work yet",
)
OVERALL = (
    "team plan has a base",
    "too small to read",
    "no shared work yet",
    "this play does not fit: mostly personal addresses",
)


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


def parse_number(text, name, whole=False):
    s = str(text).strip()
    if "," in s:
        fail(f"{name} is '{s}'. Use a full stop for decimals and no thousands separators.")
    try:
        x = float(s)
    except ValueError:
        fail(f"{name} is '{s}', which is not a number.")
    if math.isnan(x) or math.isinf(x):
        fail(f"{name} is '{s}'; it must be a finite number.")
    if x < 0:
        fail(f"{name} is {s}; it cannot be negative.")
    if whole and x != int(x):
        fail(f"{name} is {s}; it must be a whole number.")
    return x


def load(path):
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
        fail(f"{path} is empty. Expected a header with domain (or email), plan and last_active.")
    rows = [r for r in csv.reader(io.StringIO(raw)) if any(c.strip() for c in r)]
    if not rows:
        fail(f"{path} has no content. Expected a header with domain (or email), plan and last_active.")
    header = [h.strip().lower() for h in rows[0]]
    if len(header) == 1 and ";" in header[0]:
        fail(f"{path} looks semicolon-delimited. Save it as a comma-separated CSV.")
    if len(header) == 1 and "\t" in header[0]:
        fail(f"{path} looks tab-delimited. Save it as a comma-separated CSV.")
    if len(set(header)) != len(header):
        dup = [h for h in header if header.count(h) > 1][0]
        fail(f"Column '{dup}' appears twice in the header of {path}.")
    if "domain" not in header and "email" not in header:
        fail(f"{path} has no column 'domain' (or 'email'). Found: {', '.join(header)}.")
    for c in ("plan", "last_active"):
        if c not in header:
            fail(f"{path} has no column '{c}'. Found: {', '.join(header)}.")
    out = []
    for i, r in enumerate(rows[1:], start=2):
        if len(r) != len(header):
            fail(f"Row {i} of {path} has {len(r)} cells; the header has {len(header)}.")
        out.append((i, {h: c.strip() for h, c in zip(header, r)}))
    if not out:
        fail(f"{path} has a header but no data rows.")
    return header, out


def labels(text):
    return {x.strip().lower() for x in text.split(",") if x.strip()}


# One money format for the whole report: whole units, unless any price or payment has cents.
MONEY = {"cents": False}


def money(x, cur, signed=False):
    sign = "-" if x < -0.005 else ("+" if signed else "")
    a = abs(x)
    body = f"{a:,.2f}" if MONEY["cents"] else f"{a:,.0f}"
    return f"{sign}{cur + ' ' if cur else ''}{body}"


def num(n, word, words=None):
    """'1 organisation', '2 organisations'."""
    return f"{n:,} {word if n == 1 else (words or word + 's')}"


NOT_EDU = set()   # domains the user says are not education, whatever their name looks like (--not-edu)


def is_edu(d, extra):
    if any(d == s or d.endswith("." + s) for s in NOT_EDU):
        return False
    return any(p.search(d) for p in EDU_PATTERNS) or any(d == s or d.endswith("." + s) for s in extra)


def can_be_parent(d):
    """False for country second-level domains such as co.uk or com.au, which are not organisations."""
    parts = d.split(".")
    return not (len(parts) == 2 and parts[0] in SLD_LABELS and len(parts[1]) == 2)


def parent_of(d, present):
    """The shortest domain in `present` that d is a subdomain of, or None."""
    parts = d.split(".")
    for k in range(len(parts) - 1, 0, -1):
        cand = ".".join(parts[k:])
        if cand != d and cand in present and can_be_parent(cand):
            # shortest first: k runs from the end, so the first hit is the shortest suffix
            return cand
    return None


def to_ascii(d):
    """Punycode form of an internationalised domain, for checking its shape only."""
    try:
        return d.encode("idna").decode("ascii")
    except (UnicodeError, ValueError):
        return None


def main():
    ap = argparse.ArgumentParser(
        description="Rank organisations where several individuals already use the product, for a team plan.",
        formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument("csv", help="user table, one row per account")
    ap.add_argument("--team-seat-price", required=True, help="team plan price per seat per month")
    ap.add_argument("--team-min-seats", default="3", help="minimum seats billed on the team plan (default 3)")
    ap.add_argument("--individual-price", help="individual paid plan price per month, if there is no monthly_paid column")
    ap.add_argument("--min-active", default="3", help="active users needed to rank an organisation (default 3, at least 2)")
    ap.add_argument("--active-days", default="30", help="a user is active if last_active is within this many days of --as-of (default 30)")
    ap.add_argument("--as-of", help="reference date YYYY-MM-DD (default: latest last_active in the file)")
    ap.add_argument("--large", default="100", help="active users at which an organisation goes to the large-organisation track (default 100)")
    ap.add_argument("--outreach", default="10", help="most organisations on the outreach list (default 10)")
    ap.add_argument("--extra-public", default="", help="more public mail domains, comma-separated")
    ap.add_argument("--public-domains", help="file with more public mail domains, one per line")
    ap.add_argument("--extra-edu", default="", help="more education domains or suffixes, comma-separated")
    ap.add_argument("--not-edu", default="",
                    help="domains that are not education although their name matches a pattern, comma-separated")
    ap.add_argument("--exclude", default="",
                    help="domains removed by hand (a hospital, a bank, a university), comma-separated: left out of "
                         "every list and total, with their subdomains, and listed as excluded by hand")
    ap.add_argument("--merge-subdomains", action="store_true",
                    help="merge each subdomain the script detects (eu.example.com) into its parent domain")
    ap.add_argument("--free-labels", default="free,basic", help="plan labels meaning free (default free,basic)")
    ap.add_argument("--paid-labels", default="paid,individual,pro,plus", help="plan labels meaning an individual paid plan")
    ap.add_argument("--team-labels", default="team,business", help="plan labels meaning already on a team plan")
    ap.add_argument("--currency", default="", help="prefix code for money, e.g. EUR (default none)")
    a = ap.parse_args()

    cur = a.currency.strip()
    seat = parse_number(a.team_seat_price, "--team-seat-price")
    if seat == 0:
        fail("--team-seat-price is 0; give the team plan's price per seat per month.")
    min_seats = int(parse_number(a.team_min_seats, "--team-min-seats", whole=True))
    min_active = int(parse_number(a.min_active, "--min-active", whole=True))
    if min_active < 2:
        fail("--min-active must be at least 2: one user is not a cluster.")
    active_days = int(parse_number(a.active_days, "--active-days", whole=True))
    if active_days < 1:
        fail("--active-days must be at least 1.")
    large = int(parse_number(a.large, "--large", whole=True))
    if large <= min_active:
        fail("--large must be greater than --min-active.")
    n_out = int(parse_number(a.outreach, "--outreach", whole=True))
    free_l, paid_l, team_l = labels(a.free_labels), labels(a.paid_labels), labels(a.team_labels)
    if (free_l & paid_l) or (free_l & team_l) or (paid_l & team_l):
        fail("A plan label appears in more than one of --free-labels, --paid-labels and --team-labels.")
    public = set(PUBLIC_DOMAINS) | labels(a.extra_public)
    if a.public_domains:
        try:
            with open(a.public_domains, encoding="utf-8-sig") as f:
                public |= {ln.strip().lower().lstrip("@") for ln in f if ln.strip() and not ln.startswith("#")}
        except (OSError, UnicodeDecodeError):
            fail(f"Cannot read the public domain list {a.public_domains} as UTF-8 text.")
    extra_edu = labels(a.extra_edu)
    NOT_EDU.update(x.lstrip("@") for x in labels(a.not_edu))
    both = sorted(NOT_EDU & {x.lstrip("@") for x in extra_edu})
    if both:
        fail(f"{both[0]} is in both --extra-edu and --not-edu. Give it to one of them.")
    excluded_asked = [x.lstrip("@") for x in sorted(labels(a.exclude))]

    header, rows = load(a.csv)
    has = set(header)
    if "monthly_paid" not in has and a.individual_price is None:
        fail("No monthly_paid column, so --individual-price (what an individual paid plan costs per month) is needed.")
    ind_price = parse_number(a.individual_price, "--individual-price") if a.individual_price is not None else None
    key_col = "domain" if "domain" in has else "email"

    users, ids, bad_labels = [], {}, {}
    seen_labels = {"free": {}, "paid": {}, "team": {}}
    for i, r in rows:
        raw = r[key_col].lower()
        if key_col == "email":
            if raw.count("@") < 1:
                fail(f"Row {i}: the email value has no '@', so no domain can be read.")
            raw = raw.rsplit("@", 1)[1]
        d = raw.lstrip("@")
        if d.startswith("www."):
            d = d[4:]
        # internationalised domains (muller-bau.de written with an umlaut) are checked in their punycode form
        shape = d if d.isascii() else to_ascii(d)
        if shape is None or not DOMAIN_RE.match(shape):
            fail(f"Row {i}: '{d}' is not a domain (expected something like example.com).")
        plan = r["plan"].lower()
        if plan in free_l:
            kind = "free"
        elif plan in paid_l:
            kind = "paid"
        elif plan in team_l:
            kind = "team"
        else:
            bad_labels.setdefault(plan or "(blank)", i)
            continue
        seen_labels[kind][plan] = seen_labels[kind].get(plan, 0) + 1
        try:
            last = dt.date.fromisoformat(r["last_active"])
        except ValueError:
            fail(f"Row {i}: last_active '{r['last_active']}' is not a date in YYYY-MM-DD.")
        uid = r.get("user_id", "") or (r.get("email", "") if key_col == "email" else "")
        if "user_id" in has and not uid:
            fail(f"Row {i}: user_id is blank.")
        if uid:
            if uid in ids:
                who = "an email address" if key_col == "email" and "user_id" not in has else f"user_id {uid}"
                fail(f"Row {i} repeats {who} first seen on row {ids[uid]}. Remove duplicates first.")
            ids[uid] = i
        shares = parse_number(r["shares_in_org"], f"Row {i} shares_in_org", whole=True) \
            if "shares_in_org" in has and r["shares_in_org"] != "" else 0
        admin = False
        if "admin_signal" in has:
            v = r["admin_signal"].lower()
            if v in ("1", "yes", "y", "true"):
                admin = True
            elif v not in ("0", "no", "n", "false", ""):
                fail(f"Row {i}: admin_signal is '{r['admin_signal']}'; use 1/0 or yes/no.")
        paid_now = 0.0
        if kind == "paid":
            if "monthly_paid" in has and r["monthly_paid"] != "":
                paid_now = parse_number(r["monthly_paid"], f"Row {i} monthly_paid")
            elif ind_price is not None:
                paid_now = ind_price
            else:
                fail(f"Row {i}: a paid user with a blank monthly_paid and no --individual-price to fall back on.")
        act = parse_number(r["activity"], f"Row {i} activity") if "activity" in has and r["activity"] != "" else 0
        label = uid if "user_id" in has else f"row {i}"
        users.append({"d": d, "kind": kind, "last": last, "shares": shares, "admin": admin,
                      "paid": paid_now, "act": act, "label": label})
    if bad_labels:
        lst = ", ".join(f"'{k}' (row {v})" for k, v in sorted(bad_labels.items(), key=lambda kv: kv[1])[:5])
        fail(f"Plan labels the script does not recognise: {lst}. Map them with --free-labels, --paid-labels "
             "or --team-labels; the script will not guess which group they belong to.")

    latest = max(u["last"] for u in users)
    if a.as_of:
        try:
            as_of = dt.date.fromisoformat(a.as_of)
        except ValueError:
            fail(f"--as-of '{a.as_of}' is not a date in YYYY-MM-DD.")
        if latest > as_of:
            fail(f"A last_active date ({latest}) is after --as-of ({as_of}).")
    else:
        as_of = latest
    cutoff = as_of - dt.timedelta(days=active_days)
    for u in users:
        u["active"] = u["last"] > cutoff

    n_users = len(users)
    pub_users = [u for u in users if u["d"] in public]
    personal_share = len(pub_users) / n_users
    MONEY["cents"] = any(abs(x - round(x)) > 1e-9 for x in [seat] + [u["paid"] for u in users])

    # domains removed by hand: each one and its subdomains
    work_domains = {u["d"] for u in users if u["d"] not in public}
    excl_hits = {}
    for x in excluded_asked:
        if x in public:
            fail(f"--exclude names {x}, a public mail domain; those accounts are already left out.")
        hit = {d for d in work_domains if d == x or (can_be_parent(x) and d.endswith("." + x))}
        if not hit:
            fail(f"--exclude names {x}, which is not a domain in {a.csv}; check the spelling.")
        excl_hits[x] = hit
    excluded_d = set().union(*excl_hits.values()) if excl_hits else set()
    excluded_rows = []
    for x in excluded_asked:
        us = [u for u in users if u["d"] in excl_hits[x]]
        excluded_rows.append((x, len(us), sum(1 for u in us if u["active"])))

    orgs = {}
    for u in users:
        if u["d"] in public or u["d"] in excluded_d:
            continue
        orgs.setdefault(u["d"], []).append(u)

    # subdomains of another domain in the file (eu.example.com and example.com)
    subs = sorted((d, parent_of(d, orgs)) for d in orgs if parent_of(d, orgs))
    merged = []
    if a.merge_subdomains and subs:
        for child, parent in subs:
            merged.append((child, parent, len(orgs[child])))
        for child, parent in subs:
            orgs[parent].extend(orgs.pop(child))

    collab_cols = "shares_in_org" in has or "admin_signal" in has
    rows_out = []
    for d, us in orgs.items():
        act = [u for u in us if u["active"]]
        payers = [u for u in us if u["kind"] == "paid"]
        team = [u for u in us if u["kind"] == "team"]
        sharers = [u for u in act if u["shares"] >= 1]
        admin = any(u["admin"] for u in us)
        n_act = len(act)
        score = n_act + 2 * len(payers) + len(sharers) + (2 if admin else 0)
        current = sum(u["paid"] for u in payers)
        per_payer = len(payers) * seat
        team_payers = max(len(payers), min_seats) * seat if payers else 0.0
        empty = max(0, min_seats - len(payers)) if payers else 0
        team_all = max(n_act, min_seats) * seat
        if team:
            track = TRACKS[5]
        elif n_act < min_active:
            track = TRACKS[2]
        elif is_edu(d, extra_edu):
            track = TRACKS[3]
        elif n_act >= large:
            track = TRACKS[4]
        elif collab_cols and not sharers and not admin:
            track = TRACKS[6]
        else:
            track = TRACKS[1]
        top = max(act or us, key=lambda u: (u["act"], u["last"], u["shares"], u["label"]))
        rows_out.append({"d": d, "users": len(us), "active": n_act, "payers": len(payers), "team": len(team),
                         "sharers": len(sharers), "admin": admin, "score": score, "current": current,
                         "team_payers": team_payers, "per_payer": per_payer, "empty": empty,
                         "team_all": team_all, "track": track, "top": top["label"]})

    ranked = sorted([o for o in rows_out if o["track"] == TRACKS[1]], key=lambda o: (-o["score"], o["d"]))
    out_list = [o for o in ranked if o["payers"] >= 2 and (o["sharers"] >= 2 or o["admin"])][:n_out]
    for o in out_list:
        o["track"] = TRACKS[0]
    prompt_list = [o for o in ranked if o["track"] == TRACKS[1]]
    below = [o for o in rows_out if o["track"] == TRACKS[2]]
    edu = sorted([o for o in rows_out if o["track"] == TRACKS[3]], key=lambda o: (-o["score"], o["d"]))
    big = sorted([o for o in rows_out if o["track"] == TRACKS[4]], key=lambda o: (-o["score"], o["d"]))
    expand = sorted([o for o in rows_out if o["track"] == TRACKS[5]], key=lambda o: (-o["active"], o["d"]))

    coloc = sorted([o for o in rows_out if o["track"] == TRACKS[6]], key=lambda o: (-o["active"], o["d"]))
    n_ranked = len(out_list) + len(prompt_list)
    if personal_share > PERSONAL_MAX:
        overall = OVERALL[3]
    elif n_ranked >= MIN_RANKED:
        overall = OVERALL[0]
    elif coloc and (n_ranked == 0 or n_ranked + len(coloc) >= MIN_RANKED):
        overall = OVERALL[2]
    else:
        overall = OVERALL[1]

    # ---------------- print
    print("# Team clusters\n")
    print(f"{num(n_users, 'account')} read. As of {as_of}, active means seen in the last {active_days} days "
          f"({sum(u['active'] for u in users):,} active). {num(len(pub_users), 'account')} ({personal_share:.0%}) "
          f"{'is' if len(pub_users) == 1 else 'are'} on public mail domains and left out: a personal address says "
          "nothing about an employer.\n")
    groups = (("free", "free"), ("paid", "individual paid"), ("team", "team"))
    found = "; ".join(f"{name}: " + (", ".join(f"{k} ({v:,})" for k, v in sorted(seen_labels[g].items())) or "none")
                      for g, name in groups)
    print(f"Plan labels as read ({found}). If a label is in the wrong group (a \"pro\" or \"plus\" plan can be a "
          "team plan in some products), rerun with --free-labels, --paid-labels or --team-labels.\n")
    print(f"## Verdict: {overall}\n")
    rule = (f"Rule: at least {min_active} active users; score = active + 2 x individual payers + active users "
            "sharing with a colleague + 2 for an admin-like signal. Outreach also needs at least 2 payers and either "
            f"2 sharers or an admin-like signal. A base needs at least {MIN_RANKED} ranked organisations "
            "(outreach plus prompt).")
    if overall == OVERALL[3]:
        print(f"{personal_share:.0%} of accounts use personal mail addresses (the limit for this play is "
              f"{PERSONAL_MAX:.0%}), so grouping by domain sees only a small part of any workplace use and the "
              f"lists below rest on {num(n_users - len(pub_users), 'account')}. Do not sell a team plan from this. "
              "Ask for a work email or company name at a natural moment (inviting a colleague, a receipt) and rerun "
              f"in a quarter. For the record: {num(n_ranked, 'organisation')} ranked.\n")
    elif overall == OVERALL[1]:
        best = max((o["active"] for o in rows_out if o["track"] in (TRACKS[1], TRACKS[2], TRACKS[6])), default=0)
        if n_ranked:
            print(f"Too small to read: only {num(n_ranked, 'organisation')} {'is' if n_ranked == 1 else 'are'} "
                  f"ranked, fewer than the {MIN_RANKED} a team plan needs as a base. Treat the lists below as "
                  f"individual leads, not a programme, and rerun monthly. {rule}\n")
        else:
            print(f"Too small to read: no organisation outside the education, large-organisation and team tracks "
                  f"has {min_active} or more active users (the most is {best}). Ranking on smaller counts would rank "
                  f"noise. Wait until organisations reach {min_active} active users, or check that the domain column "
                  "holds work domains.\n")
    elif overall == OVERALL[2]:
        print(f"{num(len(coloc), 'organisation')} {'has' if len(coloc) == 1 else 'have'} {min_active} or more active "
              f"users but nobody there shares with a colleague or shows an admin-like signal, and only "
              f"{num(n_ranked, 'organisation')} {'does' if n_ranked == 1 else 'do'}. People at the same domain who do "
              "not work together are not a team; there is little to sell yet. Make sharing with a colleague easier "
              "first.\n")
    else:
        print(f"{num(len(out_list), 'organisation')} for outreach and {len(prompt_list):,} for an in-product prompt, "
              f"out of {num(len(orgs), 'work domain')}. {rule}\n")

    def density(o):
        return f"{o['sharers'] / o['active']:.0%}" if o["active"] >= DENSITY_MIN else "too few to read"

    def payers_cell(o):
        if not o["payers"]:
            return "no payers yet"
        cell = f"{money(o['team_payers'], cur)} ({money(o['team_payers'] - o['current'], cur, signed=True)})"
        if o["empty"]:
            cell += f", incl. {num(o['empty'], 'empty seat')}"
        return cell

    def table(lst, with_top=False):
        head = ("| Rank | Domain | Active | Payers | Sharing density | Admin signal | Score | Pays now / month | "
                "Team plan, payers only (seat minimum applied) | Team plan, all active |")
        if with_top:
            head += " Contact first |"
        print(head)
        print("|" + "---|" * (head.count("|") - 1))
        for k, o in enumerate(lst, 1):
            line = (f"| {k} | {o['d']} | {o['active']} | {o['payers']} | {density(o)} | {'yes' if o['admin'] else 'no'} | "
                    f"{o['score']} | {money(o['current'], cur)} | {payers_cell(o)} | "
                    f"{money(o['team_all'], cur)} |")
            if with_top:
                line += f" {o['top']} |"
            print(line)
        print()

    nofit = overall == OVERALL[3]
    if nofit and (out_list or prompt_list):
        print("## Organisations seen (for the record, not for outreach)\n")
        print("Listed so you can see what the verdict rests on. No contact is named and no revenue is estimated, "
              "because the play does not fit this customer base.\n")
        table(out_list + prompt_list)
    if out_list and not nofit:
        print("## Outreach list\n")
        print("Send the first message to the user named under \"Contact first\" (most active). Do not mention "
              "colleagues by name or what they store.\n")
        table(out_list, with_top=True)
    if prompt_list and not nofit:
        print("## In-product prompt list\n")
        print("Show the team-plan prompt to active users in these organisations when they next share with a "
              "colleague or invite one.\n")
        table(prompt_list)
    if big:
        print("## Large organisation track\n")
        print(f"{num(len(big), 'domain')} with {large} or more active users. These need an account plan, not a "
              "self-serve prompt. A domain this big can also be a mail provider missing from the public list: "
              "check before contacting anyone.\n")
        table(big)
    if edu:
        print("## Education track\n")
        print("Domains reach this track by name pattern or --extra-edu. A company caught by a pattern (a name "
              "starting hs- or containing \"universit\") comes back with --not-edu.\n")
        print("Universities and schools buy differently (departments, procurement, student pricing) and many users "
              "are students. Kept out of the ranking.\n")
        table(edu)
    if expand:
        print("## Existing teams with members outside the team\n")
        print("| Domain | On team plan | Active | Individual payers outside | Free users |")
        print("|---|---|---|---|---|")
        for o in expand:
            print(f"| {o['d']} | {o['team']} | {o['active']} | {o['payers']} | {o['users'] - o['team'] - o['payers']} |")
        print()

    if coloc:
        print("## Co-located, no shared work yet\n")
        print(f"{num(len(coloc), 'domain')} {'reaches' if len(coloc) == 1 else 'reach'} {min_active} active users but "
              "nobody there shares with a colleague or shows an admin-like signal. Not ranked; recheck next month: "
              + ", ".join(o["d"] for o in coloc[:10]) + (" and others." if len(coloc) > 10 else ".") + "\n")
    print("## Below the threshold\n")
    near = [o for o in below if o["active"] == min_active - 1]
    print(f"{num(len(below), 'work domain')} {'has' if len(below) == 1 else 'have'} fewer than {min_active} active "
          f"users and {'is' if len(below) == 1 else 'are'} not ranked; {len(near):,} of them "
          f"{'is' if len(near) == 1 else 'are'} one active user short.\n")

    if excluded_rows:
        print("## Excluded by hand\n")
        print("Removed with --exclude after the hand check; left out of every list and total above and below.\n")
        for x, n_acc, n_act in excluded_rows:
            subs_note = sorted(d for d in excl_hits[x] if d != x)
            extra = f", including {', '.join(subs_note)}" if subs_note else ""
            print(f"- {x}: {num(n_acc, 'account')}, {n_act:,} active{extra}.")
        print()
    if merged:
        print("## Subdomains merged\n")
        print("Merged into their parent domain with --merge-subdomains before ranking:\n")
        for child, parent, n in merged:
            print(f"- {child} into {parent} ({num(n, 'account')}).")
        print()
    elif subs:
        print("## Possible duplicates\n")
        for child, parent in subs[:10]:
            print(f"- {child} may be part of {parent}.")
        more = f" ({len(subs) - 10} more not shown)" if len(subs) > 10 else ""
        print(f"\nIf they are the same organisation, rerun with --merge-subdomains{more}.\n")

    if (out_list or prompt_list) and not nofit:
        lst = [o for o in out_list + prompt_list if o["payers"]]
        tot_now = sum(o["current"] for o in lst)
        tot_per = sum(o["per_payer"] for o in lst)
        tot_min = sum(o["team_payers"] for o in lst)
        n_pay = sum(o["payers"] for o in lst)
        n_empty = sum(o["empty"] for o in lst)
        print("## Revenue if every ranked cluster moved its payers to the team plan\n")
        print(f"- Paid now by {num(n_pay, 'individual payer')} in ranked clusters: {money(tot_now, cur)} a month.")
        print(f"- Billing only those payers, one seat each: {money(tot_per, cur)} a month "
              f"({money(tot_per - tot_now, cur, signed=True)}).")
        if n_empty:
            print(f"- With the {min_seats}-seat minimum applied: {money(tot_min, cur)} a month "
                  f"({money(tot_min - tot_now, cur, signed=True)}), of which {money(n_empty * seat, cur)} is "
                  f"{num(n_empty, 'empty seat')} nobody uses yet. That part is real only if the organisation "
                  "accepts paying for seats it does not fill.")
        else:
            print(f"- The {min_seats}-seat minimum adds no empty seats here.")
        if tot_per < tot_now:
            print("- The team seat costs less than what these payers pay now, so moving them alone loses revenue; "
                  "the case rests on control and on free users joining.")
        print("- The \"all active\" column is a ceiling: it assumes every active free user becomes a paid seat.\n")

    print("## What this does not show\n")
    print("- That the people at one domain work together. A domain match cannot tell a team from contractors, "
          "alumni who kept an address, people using a work address for personal files, or a holding company "
          "with separate subsidiaries.")
    print("- Who controls the budget. The most active user is the best first contact, not necessarily the buyer.")
    print("- Whether they want central control. Ranking shows where several people already use the product, "
          "not demand for a team plan; the prompt and the outreach test that.")
    print("- Anything about accounts on personal addresses, which are left out entirely.")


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
