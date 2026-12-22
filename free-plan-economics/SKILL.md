---
name: free-plan-economics
description: Decide whether a free plan pays for itself and where to set its limit, from your own numbers, using what Dropbox's early decks and 2018 filing show about its free tier (2 GB free against a 9.99 dollar plan, paid search at 233 to 388 dollars per acquisition, gross margin rising from 33% to 67%, dormant free accounts closed). Computes the cost of a free user, the break-even conversion rate, the value of a free user including the sign-ups they bring, cohort payback, the saving from closing dormant accounts, and whether a partner bonus offer (extra allowance for two years, as in the device-maker deals) will pay. Includes a script. Use this whenever the user asks whether to launch, keep, cut or change a free plan, freemium tier or free allowance, what free users cost, what conversion rate they need, where to put the paywall or usage limit, whether to delete inactive free accounts, whether a bundle or preinstall deal with a partner is worth it, or quotes "only 4% of Dropbox users pay".
---

# Free plan economics

A free plan is an acquisition channel with a running cost. This skill works out, from the user's own cohort data and bills, what one free sign-up costs over its life, what it returns through conversion and through the sign-ups it brings, and the conversion rate at which the plan breaks even. It hands back a verdict, the input the verdict depends on most, a limit that normal use grows into, a dormant-account policy, and, if a partner deal is on the table, whether a time-limited bonus will pay.

## What Dropbox actually did

1. **Freemium was the plan from the first document (2007).** Drew Houston's Y Combinator application proposed a freemium model with 1 GB free and perhaps 5 dollars a month or less for 10 GB. On Hacker News that April he wrote that a set amount would be free.
2. **Launch pricing, 11 September 2008.** The public launch post set 2 GB free, which "will always be free", and 50 GB for 9.99 dollars a month or 99.99 dollars a year. Beta users kept the space they already had. The free allowance stayed at 2 GB through the 2018 filing while the roughly 10-dollar paid plan grew from 50 GB to 1 TB (TechCrunch reported the 1 TB plan in August 2014; the filing lists Plus at 1 TB for 9.99 dollars a month).
3. **Paid search failed, early 2009.** Houston's April 2010 deck says they hired a search and affiliate marketer, built landing pages, and for paid-search arrivals hid the free option and offered a time-limited trial instead. Cost per acquisition came out at 233 to 388 dollars against a 99-dollar product, which the deck calls "Economics totally broken". The causes listed: obvious keywords were bid up, the long tail had little volume, and hiding the free option was "shady, confusing, buggy". The conclusion: search harvests demand, it does not create it.
4. **Partner bonuses, 2011 to 2012** (press reports, not Dropbox figures). HTC gave 3 GB extra on Sense 3.5 phones from September 2011 (Engadget and 9to5Google). Engadget reported up to 25 GB extra for two years on HTC Sense 4.0 (February 2012) and Galaxy S III owners topped up to 50 GB for two years after registering (May 2012). For the Galaxy Note II and Galaxy Camera (30 August 2012), the press release reproduced by Engadget gave 50 GB for two years, with Dropbox preinstalled, and required completing the get-started guide to qualify.
5. **Partners were small, as of 2017.** The 2018 filing says only a small proportion of registered users came through paid marketing and distribution partnerships with hardware makers. No user count from any device partner was ever published.
6. **The filing's numbers (Form S-1, filed 23 February 2018, years to 31 December):**

   | | 2015 | 2016 | 2017 |
   |---|---|---|---|
   | Paying users | 6.5M | 8.8M | 11.0M |
   | Revenue per paying user (year) | 113.54 dollars | 110.54 dollars | 111.91 dollars |
   | Cost of revenue | 407.4M dollars | 390.6M dollars | 368.9M dollars |
   | Gross margin | 33% | 54% | 67% |

   Revenue per paying user is revenue divided by the average of opening and closing paying users; each Business seat counts as one. Cost of revenue covers storage and delivery for both paying and free (Basic) users. The filing gives no cost for a free user.
7. **Why the margin doubled.** During 2015 and 2016 most user content moved from third-party storage to Dropbox's own infrastructure, finished in the fourth quarter of 2016.
8. **Dormant free accounts were closed.** The filing says Dropbox closed some long-inactive free accounts, those with no activity for a year who did not respond to emails, to cut storage cost.
9. **What the free tier was for.** The filing calls the free plan a major funnel for conversions and also says "A majority of our registered users may never convert." At 31 December 2017 there were over 500 million registered users and 11 million paying. About 300 million registered users had at least one trait common among payers (a business email domain, certain devices, or certain developed-market countries plus a linked computer), and nearly every paying user had one. Over 90% of revenue came through self-serve channels.
10. **Costs arrive before revenue.** The filing notes costs are expensed when a user starts using the product, so user growth can raise costs ahead of revenue early in a subscription. It also says the January 2015 cohort's monthly subscription amount doubled in under three years.

## What the legend gets wrong

- **"Only 4% of Dropbox users pay."** The figure comes from a February 2012 MIT Technology Review interview in which the interviewer, not Houston, said "96 percent of your users pay nothing". Houston did not confirm it, and in April 2009 he declined to give a split to TechCrunch. Do not use it as a benchmark.
- **"2.2% pay" from the filing.** 11 million paying over 500 million registered is 2.2% (our arithmetic), but it is a 2017 ratio over registrations that include duplicate and dead accounts; the filing says unique people are fewer than registrations, so the share of people who pay is higher. It says nothing about 2009 to 2013. Do not project it back and do not use it as a target.
- **"Storage was cheap, so free cost nothing."** In 2015 cost of revenue was about two thirds of revenue (33% gross margin). The margin came from building its own infrastructure and from closing inactive free accounts. Free storage was a real cost that needed managing.
- **"Free users pay for themselves through referrals."** A reasonable model, and the one this skill computes, but Dropbox never published a cost per free user, a value per free user or a free-to-paid conversion rate. Nobody can quote Dropbox's numbers for these; the skill takes them from the user.
- **"233 to 388 dollars per customer."** The deck gives the range as cost per acquisition with no stated denominator (per sign-up, per trial or per paying customer). Quote it as the deck does.
- **"Samsung preinstalls drove Dropbox's growth."** No partner figure exists. The only statement is the filing's "small proportion", as of 2017, together with paid marketing.
- **"The 2015 cohort doubled its conversion."** The filing's cohort claim is about monthly subscription amount, not conversion rate.

## The mechanism

Free became the acquisition channel because nothing else paid. Search could not create demand for a category people did not know they needed, and at 233 to 388 dollars per acquisition a product priced at 99 dollars a year could not earn it back. A free tier let word of mouth and sharing do the acquiring, and the cost moved from a marketing budget to a storage bill.

It held up because of three conditions. The free user's need grows with use: files accumulate, so normal use walks the user towards the 2 GB limit and the upgrade reason arrives on its own, at a moment when the user already depends on the product. A free user exposes the product to everyone in a shared folder, so free users bring sign-ups. And paid revenue of about 110 dollars a year per paying user, with storage costs per GB falling and the company's own infrastructure lowering them further, was enough to carry a large free base.

A partner bonus is a deferred version of the same limit. Extra allowance for two years lets usage grow past the free limit; at expiry the user either pays or drops back to the free limit after filling much more. That only works if usage has passed the limit by expiry. Gating the bonus on finishing the get-started guide, as in the Note II offer, meant storage went to users who had actually set the product up.

## Fit check

| Condition | If it does not hold |
|---|---|
| Free users' need for the product grows with use (storage, history, projects, seats, volume) | No limit that use grows into, so free is permanent for most users. Use a time-limited trial or a paid plan instead. |
| Free users bring other users (sharing, invites, visible output) | Free has no acquisition value beyond conversion. Run the model with `--referrals 0`; it must pay on conversion alone. |
| The marginal cost of a free user is small and falling (storage, light compute) | With heavy compute or human service per user, keep the free tier tiny or switch to a trial. |
| The paid product is a subscription | A one-off purchase (a will, a tax return, a single report) fits a free plan and a trial badly, and the script cannot model it. Offer a free draft or preview instead, with payment to finish. |
| Category is new and people do not search for it | If demand already exists in search, paid acquisition may pay and freemium may be unnecessary. Check with `demand-harvest-check`; if it is not installed, compare cost per paying customer with lifetime gross profit per paying customer, buy users through search only where lifetime gross profit is larger, and keep spend small while payback takes more than a year. |
| The user can produce at least a rough cohort curve (activity and conversion by month since sign-up) | Without it the model rests on guesses. Run it anyway with stated assumptions, label the verdict provisional, and instrument cohorts first. |

**Do not run this play** when free users neither grow into a limit nor bring others: the free plan is then pure cost, whatever the conversion. Say so, recommend a trial or a reverse trial (full product for a fixed period, then a choice), and stop.

## What to get from the user

Ask once, in one message, for whatever is missing below. If the user cannot supply something, state the assumption you are making, mark it in the output under Assumptions, and carry on. Never stall waiting for data.

- **The unit that grows with use** (GB, projects, documents, seats, messages, minutes) and the current or planned free limit in that unit.
- **Cohort curve by month since sign-up, ideally 12 to 24 months:** the share of sign-ups still active on the free plan, the cumulative share that has converted to paid, average usage per active free user, and how many sign-ups each month's figures rest on.
- **Costs:** the infrastructure cost per unit per month, support cost per active free user per month, and whether dormant accounts cost as much as active ones (they do for storage; much less for compute).
- **Paid side:** revenue per paying user per month, gross margin on paid, monthly paid churn.
- **Spread:** sign-ups brought per active free user per month (from the sign-up source data; see `signup-source-ledger`), and what a sign-up costs through the cheapest paid channel that works.
- **Policy:** whether inactive accounts are closed now, and after how long.
- **For a partner deal:** expected activations, bonus size and length, usage at activation and growth per month, the partner fee, and whether the bonus is gated on an activation step.

## Procedure

1. **Name the unit and check the fit.** State the unit that grows with use and the current limit. Go through the fit check. If the do-not-run outcome applies, say so and stop.

2. **Build the cohort curve.** From sign-up cohorts at least as old as the horizon, pooled:
   - `active_share` for month m: users of those cohorts active on the free plan in month m, divided by the cohorts' sign-ups. Count only users still free; converted users are in `cumulative_paid`.
   - `cumulative_paid` for month m: users who have paid at any point by month m, divided by sign-ups.
   - `usage`: average units held or used by active free users in month m.
   - `observed_users`: sign-ups in cohorts old enough to have reached month m. Older months rest on fewer cohorts, which the script checks.

   If the user has only one overall conversion rate, leave `cumulative_paid` out and pass `--conversion`; the script spreads it evenly over the horizon and says so. `assets/example_curve.csv` shows the format.

3. **Cost a unit.** Cost per unit per month is the part of the infrastructure bill that scales with the unit (storage, bandwidth, compute) divided by units served that month. Support per active free user is free-user tickets times cost per ticket, divided by active free users. Do not load fixed engineering cost onto free users: the question is the marginal cost of one more.

4. **Run the model.**

   ```
   python scripts/free_plan_model.py model assets/example_curve.csv --unit-cost 0.09 --support-cost 0.02 --arpu 8 --gross-margin 0.75 --paid-churn 0.025 --referrals 0.03 --cac 30 --free-limit 5 --currency USD
   ```

   | Flag | Meaning |
   |---|---|
   | `--unit-cost` | cost per unit per month, used with the `usage` column (or `--serve-cost`, a flat monthly cost per active free user, when there is no usage column) |
   | `--support-cost` | support per active free user per month |
   | `--dormant-cost` | monthly cost of a dormant account; default is what an active user's serving cost in the month the account went quiet (a dormant account keeps what it held then), without support, right for a unit that is held (storage, seats, projects). Pass `--dormant-cost 0` when the unit is used up each month (minutes, credits, messages): the default can then triple the cost |
   | `--arpu`, `--gross-margin`, `--paid-churn` | revenue per paying user per month, margin on it, monthly paid churn |
   | `--referrals` | sign-ups each active free user brings per month |
   | `--cac` | what a sign-up costs through another channel; each brought sign-up is credited at this unless `--signup-value` is given |
   | `--close-after` | close accounts after this many inactive months; without it the main numbers keep every account and the saving is shown for 12 months |
   | `--free-limit` | the free allowance in the usage unit; usage above it is not costed |
   | `--conversion`, `--horizon` | a single conversion rate by the horizon, and the number of months to model (the script never extrapolates past the curve) |

   Rates are fractions (0.75) or carry a percent sign (75%); a bare 75 is refused. Money is printed with the `--currency` code.

   **What the example prints.** The example is a made-up photo backup app: 24 months, 5 GB free limit, conversion stepping up from month 14 as usage nears the limit (the planted effect), and dormant accounts holding their files. With the command above it prints **"pays only as an acquisition channel"**: a free sign-up costs USD 3.23 over 24 months against USD 2.78 of conversion profit, a direct value of -USD 0.45, and break-even conversion on conversion alone is 5.77% against 5.00% measured (interval 4.60% to 5.43% on 530 of 10,600 sign-ups). It warns that the USD 30 credit per brought sign-up is far more than a sign-up is worth after its own free cost; credited at that net figure the reading would be "does not pay", so the channel reading needs care. Closing accounts after 12 inactive months would save USD 0.52 per sign-up. Add `--close-after 12` and the verdict becomes **"too close to call"**: the base case just pays on conversion alone (direct value USD 0.07, break-even 4.87%, payback in month 24), but that flips inside the interval of the measured conversion rate. The average active user reaches the limit in month 18. Beside the verdict it sizes what the 24 months leave out (USD 9.22 more from users still paying, against a rough USD 6.27 free-cost tail, enough to change the reading) and, in the table, how much of the cost is dormant accounts (41% at the default dormant cost).

5. **Read the verdict.** The script picks one of these:

   | Verdict | Meaning | What to do |
   |---|---|---|
   | pays on conversion alone | Conversion profit covers every free sign-up's cost | Keep the plan; spend effort on spread and on the limit |
   | pays only as an acquisition channel | Free loses money per sign-up, but less than buying the sign-ups it brings | Keep it only if you would really buy those sign-ups at that price; cut cost (step 6) and test the limit (step 7) |
   | does not pay | Loses money even with credit for brought sign-ups | Cut cost, lower the limit for new sign-ups, or replace free with a trial |
   | too close to call | A 10% move in one input, or the conversion interval, changes the verdict | Measure the named input before deciding |
   | cannot tell yet | The measured conversion rests on fewer than 10 conversions or 200 sign-ups | Wait for the number of sign-ups the script names |

   Then read, in this order: the break-even conversion against the measured one (the gap is the margin of safety); the sensitivity table (any input whose 25% move changes the verdict is what to measure next; if none does, the verdict holds); the cross-check line (if every brought sign-up behaves like the first, is the loop worth anything, or do extra sign-ups add to a loss); payback month.

6. **Decide on dormant accounts.** The script prints the saving from closing accounts after `--close-after` months. Recommend closure when the saving is a material share of free cost, with the Dropbox safeguards: only after long inactivity (Dropbox used a year), only after emails that go unanswered, and with a way to download data first. Check how many closed users would have come back: if reactivation after N inactive months is above a few percent, lengthen N.

7. **Set the free limit so normal use grows into it.** The limit should be reached by an ordinary active user after the habit has formed and before they would drift away. From the curve:
   - The habit point is where `active_share` stops falling steeply (in the example, around month 6).
   - The limit should sit at the usage of a median active user some months after that. The script's "Free limit" line gives the month the average reaches it; ask for usage percentiles by month to see the spread, since averages hide it.
   - Reached in month 1 or 2: the limit is met before the user depends on the product, so expect abandonment, not upgrades. Never reached within the horizon: normal use gives no upgrade reason, and conversion relies on features alone.
   - The script assumes usage accumulates. For a unit that resets each month (minutes, credits, messages) its "month the limit is reached" line does not apply: set the limit from the distribution of monthly usage, at a level most casual users stay under and most users who later paid exceeded.
   - Test a new limit on new sign-ups only, by cohort, for at least the months it takes to reach it, measuring conversion and active share; plan the test with an experiment-sizing tool. Never cut the allowance of existing free users without notice: Dropbox promised its 2 GB would always be free and let beta users keep their space.

8. **If a partner deal is proposed, run partner mode.**

   ```
   python scripts/free_plan_model.py partner --activations 40000 --bonus 45 --bonus-months 24 --start-usage 1.5 --usage-growth 0.35 --unit-cost 0.04 --free-limit 5 --paid-price 8 --gross-margin 0.75 --conversion-at-expiry 0.06 --paid-churn 0.025 --partner-fee 0.5 --currency USD
   ```

   `--bonus` is extra units on top of `--free-limit`; `--start-usage` is units per user in month 1 and `--usage-growth` is added each month after; `--value-months` (default 12) is how many paid months a conversion is worth; `--monthly-dropoff` (default 0) is the share of activated users who stop using it each month. Left at 0, every activated user is costed for the whole period, an upper bound. Verdicts: **pays back**, **does not pay back**, **only a cost: expiry is invisible** (usage at expiry is under the free limit, so nothing happens when the bonus ends), **too close to call**. The example prints "does not pay back": cost per activated user USD 5.80, usage at expiry 9.55 GB against a 5 GB limit (expiry is felt), break-even conversion at expiry 9.23% against 6% assumed. With `--usage-growth 0.1` usage at expiry is 3.8 GB and the verdict becomes "only a cost: expiry is invisible".

   Then design the deal: gate the bonus on the user's activation step, as the Note II offer did with the get-started guide (see `activation-event-finder` to choose it); count activations, not devices shipped; set bonus length so typical usage passes the free limit before expiry; tell users before expiry what happens to data above the limit.

9. **Write it up** with the template below. Lead with the verdict and the one input to measure next.

## Output template

```markdown
# Free plan economics: <product>

## Verdict
<script verdict>, in one sentence with the two numbers it rests on
(direct value per sign-up; break-even conversion against measured conversion).

## What a free user costs and returns
Table from the script: cost over the horizon, conversion profit, direct value,
sign-ups brought, value including them, payback month, per 1,000 sign-ups.

## What the answer depends on
The most sensitive input, its current source, and how to measure it better.

## Free limit
Where the limit sits against usage by month; recommended limit; test design
(new sign-ups only, cohorts, months to run, what is measured).

## Dormant accounts
Saving from closure after N months, the safeguards, the reactivation check.

## Partner offer (if any)
Cost per activated user, usage at expiry against the limit, break-even conversion
at expiry, the activation gate, what users are told before expiry.

## Next steps
Numbered, each with an owner and a date.

## Assumptions
Every input that was assumed rather than measured, with the value used.
For any test proposed: the metric, the cohorts compared, the run length,
and what result counts as failure (for a limit change: conversion by month N
not above the old limit's, or active share at month 3 lower by more than the
agreed margin).
```

## Guardrails

- **Do not quote "4%" or "2.2%" as Dropbox's conversion rate.** The first is an interviewer's figure; the second is a 2017 ratio over registrations. Dropbox never published a free-to-paid conversion rate.
- **Do not hide the free option from people who arrive through ads.** Dropbox tried it and its own deck judged the result confusing and buggy. Advertising rules in many places also require the offer shown to match what is sold.
- **Promises about free are commitments.** "Free forever" language, allowance cuts for existing users and account closures need advance notice, a way to export data, and a check of consumer protection and contract terms in each market.
- **Closing accounts deletes personal data.** Follow the stated retention policy, the data protection rules that apply (deletion must be complete and logged), and tell users in advance by a channel they actually read.
- **Partner offers must state what happens at expiry** in the offer itself. If a bonus or trial turns into a paid subscription automatically, check the automatic-renewal and consent rules in each market.
- **Label every number by source.** Measured on the user's cohorts, entered as an assumption, or borrowed from Dropbox history. Never present a Dropbox figure as a benchmark for the user's product.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `demand-harvest-check`: before paying for search, check that people already search for the category and that cost per paying customer is below lifetime gross profit per paying customer, keeping spend small while payback takes more than a year.
- `signup-source-ledger`: count sign-ups by source to get the sign-ups each free user brings; without it, use sign-ups from invites and shared links divided by active free users per month.
- `product-currency-referral`: pay referral rewards in the product's own unit (extra allowance), sized against the free limit and the paid plan so a reward never makes paying unnecessary.
- `activation-event-finder`: find the early action that predicts retention and gate bonuses on it; without it, gate on the step that most retained users completed in their first week and that few users who left took (keen users do everything more, so a step common to both groups predicts nothing).
- `collaboration-loop`: grow through work shared with non-users, the source of most brought sign-ups in a sharing product; without it, count the non-users who open a shared item and how many sign up.
- `team-cluster-finder`: find organisations where several free and paid individuals already work, the next revenue step after the free plan pays.

## Sources

- Drew Houston, Y Combinator application (2007): https://www.ycombinator.com/apply/dropbox
- Drew Houston, comments on "My YC app: Dropbox", Hacker News (April 2007): https://news.ycombinator.com/item?id=8863
- Drew Houston, "Dropbox launches to the public!", Dropbox blog (11 September 2008): https://blog.dropbox.com/topics/company/dropbox-launches-to-the-public
- Drew Houston, "Startup Lessons Learned" deck (April 2010): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Dropbox, Form S-1 (filed 23 February 2018): https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
- MIT Technology Review, interview with Drew Houston (21 February 2012): https://www.technologyreview.com/2012/02/21/187561/dropbox-founder-drew-houston-simplifies-the-cloud/
- TechCrunch, Dropbox at 1 million members, Houston declines a paid split (24 April 2009): https://techcrunch.com/2009/04/24/dropbox-now-effortlessly-syncing-files-for-1-million-members/
- TechCrunch, 1 TB Pro plan for 10 dollars a month (27 August 2014): https://techcrunch.com/2014/08/27/dropbox-pro-update/
- Engadget, HTC Sense 3.5 offer (22 September 2011): https://www.engadget.com/2011-09-22-htc-strikes-dropbox-deal-will-offer-5gb-free-on-sense-3-5-phone.html
- Engadget, HTC Sense 4.0 offer (26 February 2012): https://www.engadget.com/2012/02/26/htc-adds-even-more-dropbox-support-in-sense-4-0-storage-upped-t/
- Engadget, Galaxy S III offer (3 May 2012): https://www.engadget.com/2012/05/03/samsung-dropbox-gsiii/
- Engadget, Galaxy Note II and Galaxy Camera offer, press release (30 August 2012): https://www.engadget.com/2012/08/30/50gb-free-dropbox-service-confirmed-for-samsung-galaxy-note-ii/
