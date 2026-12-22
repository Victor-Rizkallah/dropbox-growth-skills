---
name: team-cluster-finder
description: Find the organisations where several individuals already use your product, rank them by a stated rule, size the revenue from moving their individual payers onto a team plan, and write the team-plan offer, the in-product prompt and its trigger, and the first outreach message, using how Dropbox went from individual users to Dropbox for Teams (launched 2011 at 795 dollars a year for five users) and what its 2018 filing says about teams that began with a personal subscriber. Works from a domain column, so no email addresses need exporting, drops public mail domains, and keeps education and very large domains on separate tracks. Includes a script. Use this whenever the user asks how to go from self-serve or bottom-up adoption to team, business or enterprise plans, which accounts to sell to, product-qualified leads, land and expand, company clusters, email-domain grouping, when to show a team upgrade prompt, or how to sell to companies whose employees already use the product.
---

# Team cluster finder

When several people at one organisation already use a product on their own, the organisation is half sold: what is missing is control, one bill and support. This skill finds those organisations in the user's account data, ranks them by a rule anyone can check, works out what moving their individual payers to a team plan would bring in, and writes the offer, the in-product prompt with its trigger, and the first message to the most active user in each cluster at the top of the list.

## What Dropbox actually did

1. **Teams were in the first plan (2007).** Houston's Y Combinator application describes syncing files across "your/your team's computers", names small teams as a target, sketches team plans from about 20 dollars a month, and an enterprise tier.
2. **Dropbox for Teams, 27 October 2011.** The press release (on the blog on 7 November) priced it at 795 dollars a year for five users sharing 1,000 GB, with extra seats at 125 dollars a year and 200 GB each. What the buyer got that individuals lacked: admin controls, central billing and phone support.
3. **The base it was sold to.** The release claimed people in over one million businesses already used Dropbox (as reproduced by Engadget; iTnews, citing Reuters, wrote that Teams launched after the company realised this). How the million was counted was never stated.
4. **Where the demand came from.** Sujay Jaswa (business development) and ChenLi Wang (business and sales operations) told SiliconANGLE that demand came from subscribers, and that buying many personal accounts was expensive for companies.
5. **Counting rule, April 2013.** Renaming the product Dropbox for Business, with single sign-on added, the company claimed use in 95% of the Fortune 500, counting a company once three or more people there used Dropbox, paying or not (TechCrunch). In November 2013 TechCrunch reported 4 million businesses and 97% of the Fortune 500 on the same kind of count.
6. **The 2018 filing, figures at 31 December 2017:**
   - over 300,000 paying Business teams;
   - 92% of the Fortune 500 had paying users, 56% had at least one Business team;
   - about 30% of the 11 million paying users were on Business team plans and another 50% used Dropbox for work on an individual plan, so about 80% used it for work;
   - over 40% of new Business teams formed in 2017 included a member who had previously paid for an individual plan;
   - "Nearly all of our largest outbound deals originated as smaller self-serve deployments";
   - about 300 million registered users had at least one of three traits common among payers, one of them a business email domain (the others: certain devices, and certain countries plus a linked computer); nearly all paying users had at least one.
7. **What is not documented.** No source describes how Dropbox moved individual users into teams in 2011 to 2013: no prompt, trigger, message or sales process. The procedure below is a design built on the mechanism, not a copy of Dropbox's process.

## What the legend gets wrong

- **"Dropbox was in 95% (or 97%) of the Fortune 500."** Those counts included any company where three or more people used Dropbox, paying or not. The paid figure appears only in the 2017 filing: 92% with paying users, 56% with a Business team. Do not quote presence as customers.
- **"One million businesses used Dropbox in 2011."** A company claim with no stated method, probably counted by email domain or survey. Treat it as marketing.
- **"80% of paying users use it for work" and "40% of new teams had a prior subscriber" describe the early years.** Both are 2017 figures. No split of personal and work use for 2011 to 2013 was published.
- **"Dropbox was a consumer product that stumbled into business."** The 2007 application already named teams and an enterprise tier.
- **"Bottom-up means no sales team."** The filing says nearly all the largest outbound deals started as self-serve use: the bottom-up base fed a sales motion, it did not replace one.

## The mechanism

Individuals adopted the product for their own work, often paying personally, then brought colleagues in by sharing folders. Once several people at one company used it, the company had a problem only it could feel: files on accounts it did not control, many small receipts, and no way to recover a leaver's work. A team plan sold the fix for that problem to people who already depended on the product, instead of selling the product to a company from scratch.

It depended on three things: a free tier and sharing that seeded several users per organisation; some of those users already paying (the 2017 figure of over 40% of new teams); and a team plan that added something only the organisation valued (control, billing, support), so it was not just a price change.

The count of three users is a counting rule, not a law. Dropbox used it to claim presence. Here it is used as the floor below which a cluster is not ranked, because two people at a domain can easily be a coincidence.

## Fit check

| Condition | If it does not hold |
|---|---|
| Users share work with colleagues inside the product | No clusters form around real work. Build sharing first with `collaboration-loop`; if it is not installed, add a way to share one item with a named colleague and count how many recipients sign up. |
| Many users sign up with a work address, or the product can ask for an organisation | With mostly personal addresses, a domain grouping misses most workplace use. Ask for a work email or company name at a natural moment (inviting a colleague, a receipt) and rerun in a quarter. |
| The team plan adds control, billing or support that an organisation values | If it is only a bundle discount, organisations have no reason to switch and individuals lose money. Define what the admin gets first (step 5). |
| The product can be used without IT approval | If IT must integrate it before any value, bottom-up use never starts; sell top-down instead. |
| The sector tolerates staff choosing their own tools | In regulated sectors unsanctioned tools can get people disciplined. Do not reach out to individuals there; go through the organisation's buying process. |

**Do not run this play** if fewer than five organisations are ranked, if more than 60% of accounts use personal addresses, or if the clusters do not share work (the script then says "too small to read", "this play does not fit: mostly personal addresses" or "no shared work yet"). Grow sharing first (`collaboration-loop`) and rerun monthly.

## What to get from the user

Ask once, in one message, for whatever is missing below. If the user cannot supply something, state the assumption you are making, mark it in the output under Assumptions, and carry on. Never stall waiting for data.

- **An export of accounts**, one row per account: an internal user id, the **domain** only (not the full email), plan, last active date, and if available: shares sent to people at the same domain, an admin-like signal, what the user pays per month, and an activity count for the last 30 days.
- **Plan names** as they appear in the export, and which mean free, individual paid and team.
- **Pricing:** the team plan's price per seat per month and minimum seats, and the individual plan's price.
- **What the team plan includes** that individual plans do not, and what is planned.
- **The region and sector** of the main users, for the privacy and outreach rules that apply.
- **Who sends outreach** (a founder, sales, success) and how many conversations a week they can hold.

## Procedure

1. **Get the export without email addresses.** Ask for the domain only, for example in SQL `lower(split_part(email, '@', 2)) as domain`. Use the internal user id, never the email, as `user_id`. Define the optional columns precisely:
   - `shares_in_org`: items this user shared in the last 90 days with recipients at the same domain.
   - `admin_signal`: 1 if the user did something an administrator does: invited three or more colleagues, asked about invoices, central billing, single sign-on or data ownership, or removed someone's access. Write down which events were used.
   - `monthly_paid`: what the user pays now per month, after discounts.
   - `activity`: active days in the last 30.

   `assets/example_users.csv` shows the format.

2. **Run the script.**

   ```
   python scripts/team_clusters.py assets/example_users.csv --team-seat-price 15 --currency USD
   ```

   | Flag | Meaning |
   |---|---|
   | `--team-seat-price` | team plan price per seat per month (required) |
   | `--team-min-seats` | minimum seats billed on the team plan (default 3) |
   | `--individual-price` | individual plan price per month, needed if there is no `monthly_paid` column |
   | `--min-active` | active users needed to rank an organisation (default 3, Dropbox's 2013 counting rule; at least 2) |
   | `--active-days` | a user is active if seen within this many days of `--as-of` (default 30) |
   | `--as-of` | reference date, YYYY-MM-DD (default the latest date in the file) |
   | `--large` | active users at which an organisation goes to the large-organisation track (default 100) |
   | `--outreach` | most organisations on the outreach list (default 10, set it to what the sender can handle in two weeks) |
   | `--extra-public`, `--public-domains` | more public mail domains (comma list, or a file with one per line) added to the built-in list |
   | `--extra-edu` | more education domains or suffixes |
   | `--not-edu` | domains that are not education although their name matches a pattern (a company called hs-logistik.de) |
   | `--exclude` | domains removed in the hand check (step 4), comma-separated, with their subdomains: left out of every list and total and listed as excluded by hand |
   | `--merge-subdomains` | merge each subdomain the script detects (eu.example.com) into its parent domain and list the merges; country second-level domains such as co.uk are never a parent |
   | `--free-labels`, `--paid-labels`, `--team-labels` | the plan names in the export; labels outside these are refused, never guessed |

3. **Read the output.** The ranking rule is fixed so two people get the same list: only organisations with at least `--min-active` active users are ranked; score = active users + 2 x individual payers + active users who share with a colleague + 2 if any admin-like signal. Each organisation lands in one track:

   | Track | Rule | What to do |
   |---|---|---|
   | outreach | ranked, at least 2 payers, and 2 sharers or an admin signal; top `--outreach` by score | A personal message to the most active user (step 7) |
   | in-product prompt | ranked, not on the outreach list | The prompt (step 6) |
   | co-located, no shared work yet | enough active users but nobody shares with a colleague and no admin signal | Nothing yet; recheck next month |
   | below threshold | fewer active users than `--min-active` | Not ranked: counts this small are noise |
   | education track | `.edu`, `.edu.xx`, `.ac.xx`, `k12`, `sch.xx`; `uni-`, `tu-`, `fh-`, `hs-`, `ph-` names in Germany, Austria and Switzerland; `univ-` in France; names containing "universit" or "hochschule" | Department or institution sales, student pricing; not this play |
   | large organisation track | `--large` or more active users | An account plan owned by sales; first check it is not a mail provider missing from the public list |
   | existing team: expansion | someone there is already on a team plan | Invite the individuals outside the team to join it |

   Sharing density (sharers over active users) is printed only from 5 active users up. The overall verdict is one of: **team plan has a base** (at least 5 organisations ranked for outreach or the prompt), **no shared work yet**, **too small to read**, **this play does not fit: mostly personal addresses** (more than 60% of accounts on public mail domains; the share is printed). The script also prints how it read each plan label: check it, since a "pro" or "plus" plan can be a team plan.

   **What the example prints.** The example is a made-up design-and-services customer base of 565 accounts, 37% on public mail domains. The script prints "team plan has a base": four organisations for outreach (northwind-labs.example first: 14 active, 6 payers, 71% sharing, admin signal, score 38), two for the prompt, meridian-health.example (112 active) on the large-organisation track, riverside.edu.example on the education track, fernhill-studio.example as an existing team with one outside payer, tidewater-legal.example as co-located with no shared work, and a warning that eu.northwind-labs.example may belong to northwind-labs.example (`--merge-subdomains` merges it). Moving the ranked clusters' 14 payers to the team plan takes them from USD 192 a month to USD 210 billed one seat each, or USD 270 with the three-seat minimum, of which USD 60 is four empty seats; quote the first figure as the revenue and the second as what the seat minimum adds. For northwind-labs.example it goes down (USD 96 now, USD 90 on the team plan): its six payers pay more than the seat price, so the gain there is the eight free active users, not the payers. One of the four outreach organisations, brightpath-dental.example, is a healthcare practice: the step 4 hand check moves it to the buyer route with `--exclude`.

4. **Check every list by hand, not only the outreach list.** In every track: is the domain an employer, and not a regional mail provider missing from the built-in list (add it with `--extra-public`) or a university or school outside `.edu` (add it with `--extra-edu`), or a company the education patterns caught by name (take it back with `--not-edu`)? Are subdomains the same organisation (`--merge-subdomains`)? Does the sharing look like work between colleagues? Is the organisation in a regulated sector (healthcare, finance, government), where the guardrails say to approach its buyers and not its staff? The script cannot know the sector, so a clinic or a bank can sit on the outreach list until this check moves it. Remove what fails with `--exclude`, rerun, and say why in the output.

5. **Write the team-plan offer.** Built from what the user's team plan actually includes. Dropbox's 2011 Teams offer is the template for the categories: admin controls, central billing, phone support.
   - **Control:** add and remove people; files stay with the organisation when someone leaves; transfer a leaver's work; see which apps are connected.
   - **Billing:** one invoice, one payment method, seats added mid-term and prorated, a purchase order if needed.
   - **Security and support:** single sign-on, an audit log, named or faster support.
   - **Price against today:** from the script's table, what the cluster's payers pay now against the team price. When the team seat price is below what individuals pay, say so; when it is above, the case rests on control and on adding the free users, so lead with those.
   - **Moving across:** each individual chooses to join; their existing work moves with them; personal files can stay personal.

6. **Write the in-product prompt and its trigger.**
   - **Trigger:** an active user in an in-product-prompt or outreach organisation shares an item with, or invites, a colleague at the same domain, or does one of the admin-signal actions. At most once every 30 days per user, never during their first week.
   - **Message:** about the user's own action, never about colleagues. It must read as true to any user who sees it, so no counts, names or "people at your company use this". For example: "Sharing with your team? A team plan puts everyone's work in one place you control, on one bill." With two buttons: see what a team plan adds, and not now.
   - **Measure it** with a holdout: randomly leave a share of eligible organisations without the prompt (by organisation, not by user) and compare team plans started within 60 days.

7. **Write the first outreach message to the most active user** in each outreach organisation (the "Contact first" column; the script gives the user id, look up the address in the product's own system). Rules: one person writes it and signs it; it refers only to this user's own use; it names what a team plan adds; it asks one question; it offers a way to opt out. Before sending, check whether the recipient's country requires prior consent (see Guardrails). A draft:

   > Subject: Running <product> for your team
   >
   > Hi <first name>, I work on <product>. You've been using it a lot lately, and people who do often end up managing it for colleagues too: adding people, sorting out who owns what when someone leaves, paying for it on their own card. Our team plan handles that: one bill, admin controls, files that stay with the organisation. Would a 15-minute call to see whether it fits be useful? If not, reply "no" and I won't write again.
   >
   > <name, role, direct contact>

   Never mention colleagues, how many people at the organisation use the product, or anything they store.

8. **Set the measures.** Per track: outreach replies, calls held and team plans started within 30 and 60 days; prompt views, clicks and team plans started against the holdout; seats per new team; share of new teams that include a previous individual payer (the 2017 filing's measure; over 40% at Dropbox). Rerun the script monthly; organisations move between tracks as they grow.

## Output template

```markdown
# Team clusters: <product>

## Verdict
<script verdict>, the number of organisations on each track, and the one
organisation to contact first.

## Outreach list
Script table, after the hand check in step 4, with anything removed and why.

## In-product prompt list
Script table (or a count and the top ten if long).

## Other tracks
Large organisations, education, existing teams, co-located without sharing:
counts, names, and the action for each.

## Revenue
Payers moved to the team plan: now against team price billed one seat per payer,
and with the seat minimum (how many empty seats it adds); the all-active
ceiling, labelled as a ceiling.

## Team-plan offer
Control, billing, security and support, price against today, moving across.

## In-product prompt
Trigger, frequency cap, copy, buttons, holdout design.

## First outreach message
Draft, sender, opt-out.

## Measures
Per track, with the 30 and 60 day read-out dates.

## Assumptions
Every input assumed rather than read from the data (labels, activity window,
prices, what counts as an admin signal). For the prompt test: the metric
(team plans started within 60 days per eligible organisation), the holdout
share, and failure (no difference from the holdout at the planned read-out,
or opt-outs and complaints above the agreed ceiling).
```

## Guardrails

- **Using account data for sales needs a lawful basis.** In the EU and UK this usually means a documented legitimate-interest assessment, a privacy notice that says account and usage data is used to offer business plans, and an easy objection route. Elsewhere check the local equivalent. Rules on unsolicited business email differ by country. Some, Germany among them, generally require prior consent even between businesses, and some require the sender's postal address in the message; others (CAN-SPAM in the US) allow a first message with an opt-out. Check the recipient's country before sending, and where consent is in doubt use the in-product prompt instead. Always identify the sender and honour opt-outs. This is not legal advice.
- **Never reveal one user's usage to another.** No names, counts, file names or activity of colleagues in prompts or messages, and never tell an employer which of its staff use the product or what they store, unless those users have joined the employer's team plan.
- **No account moves into an organisation's control without the user's consent.** Joining a team gives the administrator control over files; a personal account must never be pulled into a team by an administrator or by the sales process alone.
- **Keep the export minimal.** Domain, not email; internal ids, not names; delete the export after the run. The outreach list stays inside the company.
- **People on public mail domains are out of scope.** Do not guess their employer from other data.
- **Regulated sectors:** do not contact individuals at organisations where using an unapproved tool may breach their employer's rules (healthcare, finance, government); approach the organisation's buyers instead.
- **Quote Dropbox's presence figures as presence.** 95% and 97% of the Fortune 500 counted any company with three users; never present that kind of count as customers, for Dropbox or for the user.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `collaboration-loop`: grow through work shared with colleagues and non-users, which is what forms clusters; without it, add one-click sharing with a named colleague and count recipients who sign up.
- `free-plan-economics`: check the free plan pays before using it to seed clusters; without it, compare the cost of serving a free user for a year with the gross profit from the share of free users who convert.
- `activation-event-finder`: find the early action that predicts retention, to judge which cluster members are real users; without it, count only users active in at least two of the last four weeks.
- `signup-source-ledger`: record where each sign-up came from, including invites from colleagues at the same domain; without it, tag sign-ups that arrive through a shared item.
- `product-currency-referral`: reward referring people outside the user's own team or organisation, in the product's own unit, never adding collaborators; without it, give both sides a small amount of the product's main allowance when the referred person becomes active.

## Sources

- Drew Houston, Y Combinator application (2007): https://www.ycombinator.com/apply/dropbox
- Jon Ying, "Introducing Dropbox for Teams", Dropbox blog (7 November 2011; press release 27 October 2011): https://blog.dropbox.com/topics/company/introducing-dropbox-for-teams
- iTnews (Reuters), Dropbox takes aim at businesses (28 October 2011): https://www.itnews.com.au/news/dropbox-takes-aim-at-businesses-278177
- SiliconANGLE, Dropbox for Teams is good for business (27 October 2011): https://siliconangle.com/2011/10/27/dropbox-for-teams-is-good-for-business/
- TechCrunch, Dropbox for Teams renamed Dropbox for Business, Fortune 500 counting rule (10 April 2013): https://techcrunch.com/2013/04/10/dropbox-for-teams-gets-dropped-in-re-branding-to-reflect-business-focus/
- TechCrunch, 200 million users and 4 million businesses (13 November 2013): https://techcrunch.com/2013/11/13/dropbox-hits-200-million-users-and-announces-new-products-for-businesses/
- Dropbox, Form S-1 (filed 23 February 2018): https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
