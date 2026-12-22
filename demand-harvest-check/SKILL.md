---
name: demand-harvest-check
description: Check, before spending on paid search, affiliates or any pay-per-click channel, whether people already search for what the product does and whether the channel can pay back, using Dropbox's failed 2009 AdWords push (233 to 388 dollars per acquisition for a 99 dollar a year product) and Houston's lesson that search harvests demand and does not create it. Includes a script that prints cost per sign-up and cost per paying customer with the denominator named, ratios to first-year revenue and gross profit, payback month, break-even cost per click, sensitivity and a plain verdict, plus a harvest-or-create read from a keyword list. Use this whenever the user asks whether to run Google Ads, search ads, paid acquisition, affiliates or performance marketing, what CAC or payback is acceptable, what they can afford per click, why paid search is not working, whether their category has search demand, or mentions Dropbox's AdWords failure.
---

# Demand harvest check

Paid search can only reach people who are already looking. This skill checks two things before money is spent: is anyone searching for the solution (harvest) or only living with the problem (create), and at the user's own cost per click, conversion rates, price, margin and retention, does a paying customer return what they cost? It hands back a verdict from a fixed list, the numbers behind it, and a test design that can tell which part failed.

## What Dropbox actually did

From Drew Houston's 2010 Startup Lessons Learned slides, under "When 'best practices' aren't best":

1. **The plan.** The slide lists the plan around the September 2008 public launch: a big launch at TechCrunch50, buy some AdWords, hire a PR firm or a VP of Marketing. Houston recalled in 2025 that the push came after the company had about a million dollars in the bank.
2. **The set-up.** They hired an experienced search and affiliate marketer, picked keywords, built landing pages, and "Hid the free account option for people arriving via paid search", replacing it with a free time-limited trial. It went live in early 2009.
3. **The result.** "Cost per acquisition: $233-$388 / For a $99 product. Fail." The 99 dollars matches the paid plan launched in September 2008 at 99.99 dollars a year (the 2018 S-1 lists it at 99 dollars a year). Against one year of price that is a ratio of 2.35 to 3.9, by our arithmetic.
4. **Houston's diagnosis on the slide.** The obvious keywords were bid up, "probably by other venture-backed startups"; the long tail had little volume; hiding the free option was "shady, confusing, buggy"; affiliates and display ads did no better; "Economics totally broken".
5. **His conclusion on the next slides.** "AdWords wasn't the problem." Nobody wakes up wishing they did not have to carry a USB drive; similar products existed but people were not looking for them. "Search is a way to harvest demand, not create it", followed by Steve Blank's three market types: existing, resegmented, new.
6. **Other accounts by Houston.** In 2011 (Mixergy): "If you don't know you have a problem, you're not typing keywords into Google." GigaOM reported in October 2010 that he called search ads "a complete bust" at a Stanford talk, paying "hundreds and hundreds of dollars" per new user. In 2025 he recalled that the early adopters who did search for Windows file sync software were "pretty bad customers" who wanted many settings that would hurt mainstream use; Arash Ferdowsi recalled that hardware partnerships and affiliate deals either needed engineering time or "didn't materialize".
7. **Sean Ellis's account (2024).** Ellis, Dropbox's first marketer, said they "tried a little bit with search" on cloud storage and backup terms, and that backup was a category but fairly expensive with little demand. He contrasts LogMeIn, which in his account grew almost entirely on paid search because a competitor was spending heavily on television and radio to create the category.
8. **Later paid marketing.** The 2018 S-1 says a "small proportion" of registered users came through paid marketing and distribution partnerships with hardware makers that pre-install the software.

## What the legend gets wrong

- **The denominator was never stated.** The slide says "cost per acquisition" without saying whether an acquisition was a sign-up, a trial or a paying customer. Retellings say "per customer", "per paying customer" or "per user"; GigaOM's report says per new user. Hiding the free plan suggests a trial or a payer, but that is inference. Always name your own denominator.
- **It was compared with one year of price, not lifetime value.** 2.35 to 3.9 times the annual price may or may not be fatal; that depends on retention and margin, which Dropbox never published for this cohort. Houston's "fail" rests on that comparison plus the lack of volume.
- **The test was confounded.** Channel (paid search) and offer (free plan hidden, trial instead) changed together, so it cannot say whether search failed or the offer did. The slide itself calls the offer variant buggy.
- **Spend, duration, volume and keyword count were never published.**
- **"Dropbox never used paid acquisition."** Wrong. The S-1 records paid marketing and pre-install partnerships, a small share of users. The 2009 failure was search for a new category at that stage.
- **"Ads don't work for startups."** Not Houston's claim. His slide says AdWords was not the problem; the market type was. Ellis's LogMeIn story shows the same channel working where demand already existed.
- **"80% of new users from word of mouth."** That figure is Ellis on LogMeIn, not Dropbox.

## The mechanism

- **Search harvests.** A search ad reaches only people who typed a query. For a product that solves a problem people do not know can be solved, searchable demand sits under adjacent terms (backup, USB, file sync), where:
  - established players and funded competitors bid up the head terms;
  - the people searching can be a different, more technical segment with different needs than the market the product is for.
- **The offer is part of the channel.** Hiding the free plan for paid visitors broke the very path (free use, then sharing, then referral) that later drove Dropbox's growth, and made the test unreadable.
- **When it works.** Paid search pays where a category name exists and people already type it: a replacement for a known product, an "alternative to X", or a category someone else is paying to create (LogMeIn in Ellis's account), and where lifetime gross profit per customer is several times the cost per click divided by the conversion rates.

## Fit check

| Condition | If it fails |
|---|---|
| A paid plan exists, with a price and a gross margin | Without a price there is nothing to pay back. Grow free usage first; see `free-plan-economics` (fallback: cost per free user against what a free user brings in through referrals and later upgrades). |
| The user can get search volumes and costs per click from an ad platform's keyword tool, or run a small test | Do not guess volumes. Run the economics on assumed rates only, say the harvest read is skipped, and endorse no test budget until a keyword export has been read. |
| Solution or category terms exist that a buyer would type | If the only searches are about the problem, the harvest verdict will be "no searchable demand". **Do not buy search.** Create demand first: `community-launch-bundle` (fallback: one launch day across the communities where the problem lives, with a demo and a capped code per venue) or `product-currency-referral` (fallback: a two-sided reward paid in product units). |
| Paid traffic can see the same offer as everyone else, or a controlled test is possible | Never remove the free plan for paid traffic alone without a control group. |

**Do not run paid search** when the harvest verdict is "no searchable demand", or the economics verdict is "does not pay back" with no input within reach of its break-even value. Say so plainly, and route the budget to demand creation.

## What to get from the user

- What the product does, in the words a buyer would use, and the market type as the user sees it (existing category, cheaper or niche version of one, or new).
- Price and billing period, gross margin, and either average paid months or monthly churn of paying customers.
- Cost per click, click-to-sign-up rate and sign-up-to-paid rate. Better: clicks, sign-ups and payers from any paid test already run.
- A keyword list with monthly searches and cost per click, from the ad platform's keyword tool, tagged by type (see step 2).
- The size of the market: how many potential buyers the user believes exist.

Ask for all of it once, in one message. If something is missing, make a stated assumption, mark it "Assumed" in the output, and carry on. Never stall. The one exception: never invent search volumes or costs per click. If none are available, skip the harvest read and say so.

## Procedure

1. **Name the market type.** From the user's description, classify it as an existing market (people know the category and search for it), resegmented (a cheaper or niche version of a known category), or new (people live with the problem and do not know a solution exists). Dropbox in 2009 was new: people searched for backup and file sync, not for what Dropbox did.

2. **Build the keyword list.** At least five solution and category terms, plus problem, competitor and brand terms. Types, which the script requires exactly:

   | Type | Example for a lab data-sync tool |
   |---|---|
   | problem | export plate reader data |
   | solution | lab instrument data integration software |
   | category | lab data management system |
   | competitor | a named competitor's product, "alternative to" queries |
   | brand | the product's own name |

   The user pulls monthly searches and cost per click from the ad platform's keyword tool. Monthly searches are estimates and count searches, not people.

3. **Run the check.**

   ```
   python scripts/paid_viability.py --cpc 14 --click-signup 0.05 --signup-paid 0.08 --price 79 --period month --margin 0.85 --churn 0.03 --currency USD --keywords assets/example_keywords.csv --market-size 400000
   ```

   - `--cpc`: cost per click. Leave it out with `--keywords` and the script uses the volume-weighted cost per click of the solution and category terms.
   - `--click-signup`, `--signup-paid`: the two rates as fractions (0.05) or with a percent sign (5%). A bare 5 is refused. From a real test use `--clicks`, `--signups`, `--payers` instead; then the minimum-sample rule applies.
   - `--spend`: the test's total spend, with `--clicks`, in place of `--cpc`; cost per click is then spend divided by clicks.
   - `--price` and `--period month|year`: annual plans are treated as paid up front, again at month 13 if the customer stays.
   - `--margin`: gross margin.
   - `--paid-months` or `--churn` (exactly one): expected months a payer stays, or monthly churn of payers. With churn, lifetime counts 120 months.
   - `--currency`: a code printed before money. Default none.
   - `--keywords`, `--market-size`: the harvest read. `--click-share` (default 0.03) is the assumed share of searches won as clicks for the volume ceiling; `--harvest-high` and `--harvest-low` (0.01 and 0.001) are the cut-offs.

   `assets/example_keywords.csv` is a made-up lab-instrument data-sync tool with 15 keywords. With the command above the script prints: verdict "does not pay back"; cost per sign-up USD 280.00; cost per paying customer USD 3,500.00; first-year revenue USD 806.22 and gross profit USD 685.28; lifetime gross profit USD 2,180.45; cost per paying customer 4.34 times first-year revenue and 5.11 times first-year gross profit; payback never; break-even cost per click USD 8.72 over the lifetime and USD 2.74 within the first year; 3.69 times one year of list price against Dropbox's 2.35 to 3.9; most sensitive to cost per click (a 38% cut would flip it). The harvest read: "thin demand: mostly creation", 2,480 solution and category searches a month against 400,000 buyers (0.62%), with problem terms 3.1 times larger, and about 0.3 paying customers a month at a 3% click share.

4. **Read the economics verdict.** Fixed list:

   | Verdict | Meaning |
   |---|---|
   | pays back within the first year | Cumulative expected gross profit per payer covers the cost per paying customer by month 12 |
   | pays back, but only after the first year | Covers it over the lifetime, not within 12 months |
   | does not pay back | Lifetime gross profit per payer is below the cost per paying customer |
   | cannot tell yet | Measured counts are too small (fewer than 10 sign-ups or 10 payers), or it pays back at one end of the measured rates' 95% intervals and not at the other; the script then prints the clicks and spend that would settle it. If both ends pay back and differ only on timing, the verdict stands and the payback month at each end is printed |

   With rates only (no counts) the verdict is marked "on assumed rates". Report both cost figures with their denominators, and the ratio to one year of list price beside Dropbox's 2.35 to 3.9, saying that Dropbox's denominator is unknown.

5. **Read the sensitivity.** The table gives the break-even value of each input with the others fixed. Cost per click and the two rates move the answer in exact proportion; the one measured least is the real risk. A row marked "not reachable" (a margin above 100%, a rate above 100%) means that lever alone cannot fix it. The grid of cost per click against sign-up-to-paid shows lifetime gross profit over cost per payer; 1.00 or more pays back.

6. **Read the harvest verdict.** Fixed list:

   | Verdict | Meaning (cut-offs are our rules of thumb) |
   |---|---|
   | demand to harvest | Solution and category searches a month are 1% or more of the stated market |
   | thin demand: mostly creation | Between 0.1% and 1% |
   | no searchable demand: create it first | Under 0.1% |
   | cannot tell | Fewer than five solution and category terms, or no market size |

   Notes the script adds: problem terms at three times solution terms or more is the Dropbox pattern; competitor terms above solution terms is the LogMeIn pattern (someone else is creating the market, harvest it on category and comparison terms, and check the ad platform's rules on bidding on competitor trademarks); brand terms are awareness you already have, not new demand. The volume ceiling shows how many payers a month the searches can deliver at all. If a test has already drawn more clicks a month than the ceiling's middle row, the click share is set too low: re-run with `--click-share` set to the test's clicks a month divided by the monthly solution and category searches.

7. **Design the test, if one is warranted.** Only after a keyword export has been read (no test budget on assumed rates alone), when the harvest verdict is not "no searchable demand: create it first", and when some input is within reach of break-even. For a new market, where nobody searches for the solution or the category, the default is no search test at all. When a test is warranted:
   - Change one thing: the channel **or** the offer. Same landing page, same free plan, same pricing as organic visitors, so the only difference is the source.
   - Never hide the free plan from paid traffic without a control group that sees it. If the offer itself is under test, split paid traffic between the two offers.
   - Budget: enough clicks for at least 10 paying customers at the assumed rates (the script prints the number when counts are too small), with a stop-loss at that spend.
   - Measure sign-up to paid on the same window as organic users, and track whether paid sign-ups invite or share at the organic rate.
   - Re-run the script with `--clicks --signups --payers` at the end.

8. **Decide.** Pays back and demand to harvest: scale until the marginal cost per click passes the break-even value. Pays back but thin: keep it small and capped by the volume ceiling; it will not be a growth engine. Does not pay back, or no searchable demand: stop, and put the budget into creating demand. Cannot tell yet: buy the clicks and spend the script names, or stop if that costs more than the answer is worth (when it says more data will not settle it cheaply, decide on price, margin, retention and cost per click instead).

## Output template

```
# Demand harvest check: <product>

## Verdicts
Economics: <one of the four>. Harvest: <one of the four>. One sentence on what to do.

## Market type
Existing, resegmented or new, and why.

## Cost and return per customer
Script table: cost per sign-up and cost per paying customer (denominators named), ratios, payback, break-even costs per click.

## Against Dropbox's 2009 result
The ratio to one year of list price beside 2.35 to 3.9, and the denominator caveat.

## Sensitivity
Break-even table; the input closest to flipping the verdict; the grid.

## Harvest or create
Volumes by type, the verdict, the pattern notes, the volume ceiling.

## Test design (if warranted)
The one variable, the control, the budget and stop-loss, the read-out date.

## How the test will be judged
Measured by: cost per paying customer from at least 10 paying customers, against the break-even value.
Failure looks like: cost per paying customer above the lifetime break-even at the stop-loss, or fewer paying customers than the volume ceiling allows for scale.

## Assumptions
Every input that was assumed, marked so the user can correct it.
```

## Guardrails

- **Name the denominator** of every cost figure. Never quote Dropbox's 233 to 388 dollars as a cost per paying customer.
- **No invented data.** Search volumes and costs per click come from the user's ad platform. If none exist, the harvest read is skipped, not estimated.
- **Same offer for paid and organic traffic** unless a controlled test says otherwise. Hiding the free plan from one source without telling anyone is the "shady, confusing, buggy" variant Houston described.
- **Ad platform rules.** Check the platform's current policies on competitor trademarks in keywords and ad text, on landing-page claims, and on affiliate disclosure before launching.
- **Affiliates disclose.** Any paid affiliate or reviewer states the relationship as the law and the platform require.
- **Privacy.** Conversion tracking follows the user's consent banner and local law; do not add tracking the banner does not cover.
- **Not financial advice.** The script is a planning aid for a marketing budget.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `community-launch-bundle`: when demand has to be created, launch in the communities where the problem lives, with a demo made for one audience and a capped code per venue.
- `product-currency-referral`: a two-sided referral paid in product units, which turns existing users into the channel paid search could not be.
- `free-plan-economics`: what a free user costs and brings in, and the conversion rate at which the free plan pays, before deciding whether to show it to paid traffic.
- `signup-source-ledger`: tag paid sign-ups as their own source so their conversion and spread can be compared with organic.

## Sources

- Drew Houston, Startup Lessons Learned slides, April 2010: https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Andrew Warner, Mixergy interview with Drew Houston, 21 December 2011: https://mixergy.com/interviews/drew-houston-dropbox-interview/
- Mathew Ingram, GigaOM, report of Houston's Stanford Accel Symposium talk, 28 October 2010: https://mathewingram.com/work/2010/10/28/search-ads-are-a-hammer-but-not-everything-is-a-nail/
- Sequoia, Crucible Moments episode with Houston and Ferdowsi, January 2025: https://www.sequoiacap.com/podcast/crucible-moments-dropbox/
- Lenny's Podcast, Sean Ellis, 5 September 2024: https://www.lennysnewsletter.com/p/the-original-growth-hacker-sean-ellis
- Drew Houston, Dropbox blog, public launch post with plan prices, 11 September 2008: https://blog.dropbox.com/topics/company/dropbox-launches-to-the-public
- Dropbox, Inc. Form S-1, 23 February 2018: https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
