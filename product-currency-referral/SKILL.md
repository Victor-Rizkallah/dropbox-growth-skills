---
name: product-currency-referral
description: Design a two-sided referral programme that pays both the sender and the friend in your product's own unit (storage, minutes, credits, seats, projects) the way Dropbox did from 2008, sized against your free and paid plans so the reward is big enough to notice and too small to replace an upgrade, capped, paid only when the friend installs or first uses the product, and asked for at the moment a user runs out. Scores candidate reward units with a script, then drafts the ask placements, the abuse controls in cost order and an optional group campaign modelled on the 2012 Space Race. Use this whenever the user asks what to give for referrals, how much free space, credits or usage to offer per invite, cash versus credits, how to cap a referral bonus, why referrals are being gamed or farmed, where to put the invite prompt, or mentions give-get, refer-a-friend, bonus quota, earn free space, Dropbox's referral programme or the Space Race.
---

# Product-currency referral

A referral reward paid in the product's own unit is cheap to give, worth most to people who use the product, and hard to turn into cash. It only works if it is sized against the free and paid plans: too small and nobody notices, too large and it replaces the upgrade. This skill scores candidate reward units, picks the reward and the cap, defines the qualifying action, places the ask, and writes the abuse controls.

It does not model referral volume or incrementality. If the referral-loop-engineer skill from the companion Airbnb set (https://github.com/Victor-Rizkallah/airbnb-growth-skills) is installed, use it for funnel forecasts, incremental unit economics and the holdout; this skill decides what the reward is made of and how big it is.

## What Dropbox actually did

1. **Context, April 2010 deck.** Houston's slides give 100,000 registered users at the September 2008 public launch, and paid search in early 2009 costing 233 to 388 dollars per acquisition "for a $99 product" (the slide never says per what: sign-up, trial or paying customer). The same deck says search harvests demand rather than creating it.
2. **Launch, around late 2008.** No dated primary source gives the launch date. Ferdowsi, recalling events about fifteen years later on Sequoia's Crucible Moments podcast, placed the turn to engineered virality after the September 2008 TechCrunch50 launch. Houston recalled on the same podcast that users went from about 100,000 to 200,000 in the programme's first 10 days.
3. **Two-sided, paid in storage.** Both sides got 250 MB (Dropbox blog, April 2012, looking back; Ivan Kirigin, who worked on growth at Dropbox, in his 2013 talk). The free plan was 2 GB. The 2010 deck says the programme was inspired by a PayPal sign-up bonus. Houston said on the same podcast that he had misremembered PayPal as paying both sides; the two-sidedness was Dropbox's own design.
4. **The ratio.** Kirigin's 2013 slide reads "2 / 0.25 / 50": free plan, referral bonus and paid plan, in GB. His point: a bonus too small next to the free plan gets ignored, and one that brings users close to the paid plan cannibalises subscriptions. He also argued that a product currency keeps users thinking in social terms, where "$2 per referral" would switch them to market terms, and that a bonus on both sides means the sender does not feel they are spamming friends.
5. **Capped from 2010 at the latest.** A user forum post of 1 April 2010 reports the referral bonus cap rising from 3 GB to 8 GB the day before; no Dropbox page confirms the date, but press in 2012 confirms the 8 GB cap. A maxed free account therefore held 10 GB against the 50 GB Pro plan (our arithmetic: a fifth).
6. **Students first, then everyone, April 2012.** Students who verified a school address got double credit by October 2010 (press; confirmed by Dropbox's blog in September 2011). On 3 April 2012 Dropbox doubled the reward for everyone: 500 MB each side, 1 GB for Pro senders, capped at 16 GB of referral space (32 referrals) for free users and 32 GB for Pro, applied retroactively to referrals already completed.
7. **Paid on install, not on sign-up.** The April 2012 post says anyone who installs Dropbox with your link counts. Kirigin says the bonus triggered only after the new user started using Dropbox. Today's help page (current terms, not 2012) shows a referral waiting for the desktop install and email verification, and marks it ineligible if the friend registers on the same computer as the sender.
8. **Asked at the moment of need.** Kirigin: users were prompted to refer when they were deep into Dropbox and ran out of space, not at sign-up. The getting-started tour introduced referrals and paid 250 MB for finishing it (Dropbox blog, November 2011). A "P.S. Get extra space free" line added to transactional emails, such as the notice that someone joined your shared folder, was in his words "the single biggest boost to referrals when normalized by the effort". No lift figure was published. A 2014 vendor blog shows undated screenshots of an invite step inside sign-up, which conflicts in emphasis with Kirigin; nobody has dated the two flows.
9. **Published results, April 2010 deck.** The programme "permanently increased signups by 60%", with no baseline, period or control. Users sent 2.8 million direct referral invites in the 30 days to April 2010. 35% of daily sign-ups came from the referral programme. Fortune reported 30% in April 2011, attributed to Houston.
10. **Abuse existed.** In March 2012 a seller on a bitcoin forum offered up to 32 referrals (16 GB). In October 2012 a Hacker News user said he bought referrals on Fiverr to reach 21.4 GB for 5 dollars. In April 2012, after a leaked app let other phones claim an HTC promotion's 23 GB, The Next Web quoted Dropbox saying it planned to remove space gained that way. One Hacker News user said in 2014 that 22 referred accounts he made in a virtual machine in 2013 were removed after three months, with the space. None of this is Dropbox policy; no figure on fraud scale was ever published.
11. **The Space Race, eight weeks from 15 October 2012.** Students, professors and others with a school email address joined their school's team. A school earned 1 point for each person who registered and installed Dropbox and 2 points for each who completed the Get Started guide. Every racer got 3 GB for two years on joining, rising to up to 25 GB for two years as the school passed levels, and kept the 500 MB referral bonus. Leaderboards by athletic conference and by country were added on 22 October. The results post (11 December 2012) reports millions of students from over 6,000 schools. Press reported that thresholds were scaled to school size; the Dropbox post read does not say so. The effect on sign-ups or retention was never published.
12. **Years later.** The 2018 S-1 says Dropbox acquired users through word-of-mouth referrals, direct in-product referrals and sharing of content. It gives no referral cost, volume or share.

## What the legend gets wrong

- **"3900% growth from a referral programme."** 4,000,000 users in January 2010 divided by 100,000 in September 2008 is 40 times, a 3,900% increase (our arithmetic). That is cumulative growth from every source. The same slide credits referrals with 35% of daily sign-ups and shared folders and other viral features with 20%, and leaves about 45% unlabelled. "3900%" appears in no Dropbox source; it comes from vendor blogs.
- **"2.8 million referrals."** They were invites sent, not sign-ups, in the 30 days to April 2010 (some retellings say February 2010, which is wrong too).
- **"60%" and "3900%" are different things.** The 60% is a step change in the sign-up rate with no stated baseline or control. Neither figure is incremental growth.
- **"500 MB each, up to 16 GB."** Those are April 2012 terms. The original reward was 250 MB each, capped at 3 GB of bonus space and then 8 GB.
- **"No upper limit."** A retelling of a Masters of Scale episode says Houston set no cap. The transcript could not be read, so it is untraced; the cap is documented from 2010.
- **"Copied PayPal."** By Houston's own later account he misremembered PayPal's incentive. PayPal's real amounts vary across retellings (5, 10, 20 dollars) and were not checked against a PayPal source.
- **"Dropbox's K-factor was 1.5 to 2."** No source. Dropbox never published a viral coefficient, invites per user, the share of users who invite, conversion per invite, a holdout, a cost per referral or the retention of referred users.
- **"35% of sign-ups" and "30%" quoted as one number.** Both are Houston's, a year apart (April 2010 and April 2011).
- **"Storage was free to give."** Cheap, not free, and Dropbox never published the cost. The idea that most bonus quota sits unused is plausible but unsourced.

## The mechanism

- **It amplified word of mouth that already existed.** Dropbox spread fastest by word of mouth before the programme (its April 2012 post says so). The reward gave people a reason to recommend today and a link that made it trackable. With no organic recommendation there is nothing to amplify.
- **The reward was the product.** Extra space is worth most to the heaviest users, pulls them back in rather than paying them off, cost Dropbox little at the margin, and could not be withdrawn as cash. All four held at once; drop one and the economics change.
- **Sized between two failure points.** 250 MB was a visible step on 2 GB (12.5%) and a capped account stayed at a fifth of the paid plan. The reward could not become a free substitute for Pro.
- **Asked when the need was sharpest.** Running out of space is when the bonus is worth most and the user's own motive to ask is strongest. The P.S. line reached users at no extra cost in messages they already opened.
- **Qualified on activation.** Paying only for an install tied the reward to a real new user and made each fake referral cost a separate machine for a few hundred megabytes.
- **Symmetry made asking comfortable.** The friend gets the same gift, so the sender is giving, not selling.

## Fit check

Check the rows in order; the first failing row decides what to do.

| Condition | If it fails |
|---|---|
| People already recommend the product unprompted ("a friend told me" in sign-up answers, direct and branded traffic, invites sent with no reward) | **Do not run this play.** A reward will not create word of mouth. Find out whether the product is a must-have with `must-have-survey` and go by its verdict, not by a point score: fix the product first only if the share "very disappointed" is clearly below the line overall and in every segment. If it cannot tell, say so and run a small pilot of the programme while the survey collects more answers. |
| The free plan limits a unit users hit (storage, minutes, credits, projects, history, seats) | No in-product currency to give. Use a cash or discount reward through a standard referral design, and expect more fraud. |
| One more unit costs you little at the margin | If every unit used costs real money (compute-heavy credits, physical goods), the reward costs nearly as much as cash. Price it with `free-plan-economics` (or cost one unit at full use) before going further, and prefer one-off capped grants. |
| The paid plan sits well above the free plan in that unit | If the gap is small, any noticeable reward pushes free users near the paid plan. Pick another unit or a different reward. |
| There is a qualifying action that costs real effort to fake (install on a new device, first real use, verified phone) | Without it you pay for fake accounts. Build the qualifying event before the programme. |
| The product is used often enough for extra units to matter | For products used rarely (once a year: tax returns, travel, moving house) the problem is frequency, not quality, so a reward in product units has little pull. Put the ask at the moment of use and prefer a one-off reward on the next use (a discount or a free use) over a quota. |

If the product spreads mainly because users share work with non-users, start with `collaboration-loop` and add this programme on top.

## What to get from the user

- The free plan and the cheapest paid plan: what each gives in every limited unit, and the paid price per month.
- Candidate reward units, and for each: proposed reward per side, cap, marginal cost per unit (per month for an allowance that persists, per unit used for a one-off grant), the share of granted units they expect to be used and how many accounts that estimate comes from, whether units can be cashed out or moved between accounts, and the cheapest way someone could fake the qualifying action and what it would cost them. If the paid plan bundles more than this unit, what one unit is worth on its own.
- Evidence of organic recommendation.
- The moments when users hit a limit, the onboarding flow, and the list of transactional and collaboration emails or notifications.
- Any group identity users share (school or company email domain, team, city, community).
- Markets served, for consent rules on invites.
- The most they would pay per completed referral, if they know it.

Ask for all of it once, in one message. If the user cannot supply something, state the assumption you make in its place, mark it as assumed in the output, and carry on. Never stall waiting for data. Two defaults the script already applies: an unmeasured utilisation is costed at full use, and with no cost limit, cost is shown but not judged.

## Procedure

1. **Check the precondition.** Look for evidence of organic recommendation (sign-up survey answers, invites sent before any reward, branded search). If there is none, say so, recommend `must-have-survey`, and stop unless its verdict says otherwise (see the fit check). If the user has sign-up source data, `signup-source-ledger` shows how much is already untracked word of mouth.

2. **List candidate units.** Every limit on the free plan that active users actually reach is a candidate. Leave out units the free plan does not limit (no pull) and time on the paid plan (it is a discount, a straight substitute for paying while it lasts; judge it as cash). The script cannot score time on the paid plan: cost it by hand as two parts and compare the sum with the most the user will pay per completed referral. Lost revenue: plan price x months given x the share of recipients who would have paid anyway (for a sender who already pays, that share is 100%). Serving cost: the paid allowance x the share of it a user on the paid plan really uses x the cost of one unit x months given, which for a product with a real cost per use (a class, a delivery, compute) can be most of the plan price. Give each candidate one CSV row in the format of `assets/example_candidates.csv`. Write `none` in `cap_referrals` if the user has not set a cap; the script will flag it. For `fake_cost`, cost the cheapest route: an email address costs almost nothing; a verified phone number about the price of a disposable number; an install on a separate machine or a first real use takes time and hardware. Where the qualifying action has a real cost or benefit to the faker (attending an event, buying something they keep), use the net cost. The optional `unit_value` column is the money value of one unit for a month (for a one-off reward, of one unit used once); give it when the paid plan bundles several units, because without it the script values one unit at the paid price divided by the paid allowance, as if the whole price paid for this unit alone, and says so.

3. **Score the candidates.**

   ```
   python scripts/reward_sizing.py assets/example_candidates.csv --currency USD
   ```

   - `--currency` is a code printed before amounts (default none).
   - `--notice-floor` (default 0.10): the smallest reward per side, as a share of the free allowance, treated as noticeable. The default sits just under the smallest referral reward Dropbox ran (12.5% of the free plan). It is a default, not a measured threshold; change it if the user has evidence.
   - `--paid-ceiling` (default 0.40): the largest share of the cheapest paid allowance a free account at the cap may reach. Dropbox ran at 20% (2010) and 36% (April 2012, until the paid plan was reported to double), our arithmetic; the default sits just above the highest. Lower it if upgrades are driven by that unit.
   - `--max-cost`: the most the user will spend per completed referral per year. Without it cost is printed but never fails a candidate.
   - `--one-off-months` (default 3): for one-off rewards, the most months of the gap between the free and paid allowances that the capped total may replace. A one-off block is spent once, so it is judged on this rather than on the paid-plan ceiling. The default is a judgement, not a measured threshold, and it is lenient: a block spent in a single month can lift a free account close to the paid plan for that month. Where one busy month is when people decide to pay (a seasonal product, a course, an event), use `--one-off-months 1`.

   The verdict per candidate comes from this fixed list, first failing check wins:

   | Verdict | Meaning | What to do |
   |---|---|---|
   | cash in disguise | Units can be cashed out, sold or moved between accounts | Make them non-transferable or drop the option |
   | uncapped | No cap on rewarded referrals | Set a cap from the workable range |
   | eats into the paid plan | A free account at the cap passes the paid-plan ceiling (recurring), or the capped total replaces more than `--one-off-months` of the gap (one-off) | Lower the cap or the reward; the script prints the cap that fits |
   | pays fraudsters | One fake referral earns more than faking it costs. A faker owns both accounts, so both rewards count | Qualify on a harder action, or lower the rewards |
   | one-sided | The sender or the new user gets nothing | Reward both sides; this play is two-sided |
   | too small to notice | Reward per side under the noticeability floor | Raise it, or choose a unit where a small grant is visible |
   | too costly | Cost per completed referral above `--max-cost` | Lower the reward or pick a cheaper unit |
   | fits near a limit | Passes, but within 80% of one limit | Usable; watch the named limit |
   | fits | Passes every check | Candidate for the programme |

   Read each candidate block for: the workable sender reward range at its cap (floor from noticeability, top from the paid-plan limit or the faking cost, whichever is lower), unit cost as a share of what a unit is worth (above 30% the reward is closer to cash than to spare capacity, and the block says so), any other checks that also fail, and the smallest single move of up to 50% that would make a failing candidate fit (or take a fitting one out). A utilisation measured on fewer than 50 accounts is "Too small to read" and is replaced by full use; the block shows the cost at the user's guess as well.

   For the example the script prints: "Minutes on first recording" **fits** (25% of free per side, a capped account at 25% of paid, USD 0.65 per completed referral in the first year, a fake earns USD 7.20, both rewards, against USD 10.00 to fake an install and first recording); "Minutes small" too small to notice (8.3%); "Minutes on sign-up" pays fraudsters (USD 14.40 against USD 2.00, and its utilisation is a guess so cost is at full use, USD 2.88); "Summary credits" uncapped; "Extra seats" eats into the paid plan (100%) and also pays fraudsters, with a note that it has no `unit_value`; "Giftable minutes" cash in disguise. A minute costs 20% of what it sells for, so the minutes candidates pass the cost check; a seat costs 41.7%, above the 30% line, and is flagged. The Dropbox reference lines follow.

4. **Choose the reward and the cap.** Take the best "fits" candidate. Give both sides the same reward unless there is a reason not to (Dropbox's free users got equal amounts; Pro senders got double, which keeps paying users referring). Set the cap from the workable range, with room to raise the reward later. Dropbox set its cap in referrals (32), so its 2012 doubling took a capped free account from 10 GB to 18 GB, 36% of the 50 GB plan (our arithmetic), until Pro was reported to move to 100 GB in July 2012. State the reward in the units the plan page uses. If changing an existing programme, decide whether the change is retroactive (Dropbox's 2012 doubling was) and write that down.

5. **Define the qualifying action.** It must show the friend is a real new user: an install on a new device, a first real use of the core action, or a verified phone number, in that order of strength. Never sign-up alone. Add a short delay before the sender is paid where the product allows reversal (a trial, a refund window). Rerun the script with the `fake_cost` of the chosen action.

6. **Place the ask.** Read `references/ask-placement.md` and produce the three Dropbox placements for this product: the need-moment prompt at every limit users hit, the step in the getting-started flow, and a P.S. line on every transactional and collaboration email sent to existing users, each with drafted copy and a test.

7. **Write the abuse controls.** Read `references/abuse-controls.md`. Produce the control list in cost order, the signals the product can capture, the 90-day review, and the public terms text, including the right to remove rewards gained by abuse.

8. **If users share a verifiable group identity, consider a group campaign.** Read `references/group-campaign.md` for the Space Race design: points only for install and guide completion, thresholds scaled to group size, rewards that expire, and a cost ceiling computed before launch. Skip this step otherwise and say so.

9. **Set up measurement.** Track, by week and by placement: share of active users who send, invites per sender, completed referrals per invite, cost per completed referral, and rewards clawed back. Report referral sign-ups as a share of all sign-ups through `signup-source-ledger`, never as growth. Incrementality needs a holdout (referral-loop-engineer in the Airbnb set covers the design; without it, hide the programme from a random 10% of users for 8 weeks and compare total sign-ups those users bring in through any route, using a "who told you about us" question).

10. **Check every claim.** Before handing back, make sure no output treats invites as sign-ups, a share of sign-ups as incremental, or cumulative growth as the programme's result, and that every Dropbox number carries its date and is labelled as Dropbox's, not a benchmark.

## Output template

```
# Product-currency referral plan: <product>

## Verdict
<the reward unit, reward per side, cap, qualifying action, and the one limit it is closest to>

## Precondition
<evidence of organic recommendation, or why the play should not run>

## Reward scorecard
<script table and the per-candidate verdicts; the Dropbox reference lines>

## Reward design
| Item | Choice | Why |
| Unit | | |
| Sender reward | | |
| Friend reward | | |
| Pro or paid sender reward | | |
| Cap | | |
| Qualifying action | | |
| Delay before payout | | |
| Retroactive on change | | |

## Where the ask goes
<need-moment prompts, tour step, P.S. inventory, from references/ask-placement.md, each with copy>

## Abuse controls
<controls in cost order, signals, review cadence, terms text>

## Group campaign (if any)
<specification and cost ceiling, from references/group-campaign.md>

## Measurement
<weekly metrics by placement; how referral sign-ups are reported; the incrementality design>

## Tests
| Test | Metric | Sample needed | Run length | Counts as failure |

## Assumptions
<every assumed input, marked, with how to replace it>
```

For each test, state the metric, the sample per arm and run length, and what result counts as failure (for example: the P.S. line produces no more completed referrals per 1,000 emails than the control after the planned sample, or unsubscribes rise by more than the agreed margin).

## Guardrails

- **Terms first.** Show the reward, the cap, the qualifying action, any expiry and the right to remove abused rewards where the user sees them before inviting. Do not claw back anything the published terms did not reserve.
- **Consent for invites.** Where messages to non-customers need prior consent (the EU and UK are the common cases; confirm locally), the default is a user-sent link: the user shares it from their own email or messaging app and the company sends nothing to the friend until they sign up. Contact import only with explicit opt-in and a visible list of who will be contacted.
- **No rewarded public posts.** Most platforms restrict incentivised posts. Dropbox paid 128 MB per social task in 2010 (connect Twitter, tweet, post to Facebook); later community posts say the account-connection tasks were removed. Do not reward posting on a social network.
- **Group campaigns and minors.** A campaign built on school email addresses may reach under-18s; check age and data rules before using a domain as eligibility.
- **Do not borrow Dropbox's numbers as benchmarks.** 60%, 35% and 2.8 million are one company's figures from 2010, with no baseline or control. They are not targets.
- **Honest reward copy.** "Free" must be free: if the bonus expires, is capped or needs the friend to install, say so in the ask.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `signup-source-ledger`: count sign-ups by fixed source categories, never relabel unknown as word of mouth, and check any growth claim with compound arithmetic.
- `collaboration-loop`: model growth from users sharing real work with non-users as its own loop, with no reward, and keep its sign-ups apart from referral sign-ups.
- `must-have-survey`: ask recent users how they would feel if they could no longer use the product and read the share "very disappointed" with its interval; fix the product first only if it is clearly below the line overall and in every segment, and treat "cannot tell" as a reason for a small pilot, not a stop.
- `activation-event-finder`: find the early action that predicts retention and use it as the qualifying action for rewards.
- `free-plan-economics`: cost a free user and the units they consume, which sets the real cost of a reward unit.
- referral-loop-engineer, in the companion Airbnb set (https://github.com/Victor-Rizkallah/airbnb-growth-skills), outside this set: funnel forecasts, incremental economics and the holdout. Without it, hide the programme from a random 10% of users and compare total new users they bring in.

## Sources

- Drew Houston, "Startup Lessons Learned" deck, April 2010 (paid search CPA, PayPal inspiration, 60%, 2.8M invites, 35% and 20%, 100,000 to 4,000,000): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Jon Ying, Dropbox blog, "Dropbox referrals are now twice as nice", 3 April 2012: https://blog.dropbox.com/topics/company/dropbox-referrals-are-now-twice-as-nice
- Jon Ying, Dropbox blog, "Schoolbox", 6 September 2011: https://blog.dropbox.com/topics/company/schoolbox
- Dropbox blog, "The Official Dropbox Guide To Getting More Space!", 21 November 2011: https://blog.dropbox.com/topics/our-community/the-official-dropbox-guide-to-getting-more-space
- Franklin Ta, Dropbox blog, "The Great Dropbox Space Race!", 15 October 2012: https://blog.dropbox.com/topics/our-community/now-announcing-the-great-dropbox-space-race
- Brian Chu, Dropbox blog, "New Space Race Leaderboards!", 22 October 2012: https://blog.dropbox.com/topics/our-community/new-space-race-leaderboards
- Franklin Ta, Dropbox blog, "One giant leap for student-kind", 11 December 2012: https://blog.dropbox.com/topics/our-community/one-giant-leap-for-student-kind
- Dropbox Help, "How to refer friends to Dropbox", current terms (page dated 2026): https://help.dropbox.com/space/earn-space-referring-friends
- Ivan Kirigin, "Growing a Monetized User Base", Growth Hacker Conference, November 2013: https://www.slideshare.net/slideshow/ivan-kirigin-growth-hacker-confernce-2013-standalone/28397162
- Sequoia, Crucible Moments, "Dropbox ft. Drew Houston" (Houston, Ferdowsi and Schreier recalling; released January 2025): https://www.sequoiacap.com/podcast/crucible-moments-dropbox/
- JP Mangalindan, Fortune, "Dropbox: 25 million users and counting", 18 April 2011: https://fortune.com/2011/04/18/dropbox-25-million-users-and-counting/
- Dropbox Form S-1, 23 February 2018: https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
- MacRumors forum user post on the 3 GB to 8 GB cap, 1 April 2010: https://forums.macrumors.com/threads/dropbox-now-extends-free-online-space-to-10-gb.886989/
- Adam Engst, TidBITS, on the April 2012 doubling, 4 April 2012: https://tidbits.com/2012/04/04/dropbox-referral-bonuses-doubled-to-500-mb-retroactively/
- Matthew Panzarino, The Next Web, on the April 2012 doubling and the earlier 8 GB cap, 3 April 2012: https://thenextweb.com/news/dropbox-doubles-the-space-that-you-get-from-referrals-to-500mb-per-signup
- AstroBetter, student referral credit doubled, 10 October 2010: https://www.astrobetter.com/blog/2010/10/10/dropbox-doubles-referral-credit/
- Jon Russell, The Next Web, on removing space claimed through the HTC promotion, 5 April 2012: https://thenextweb.com/news/dropbox-warns-illegitimate-users-against-nabbing-htc-storage-but-will-it-be-able-to-spot-them
- Bitcointalk thread selling referrals, March 2012: https://bitcointalk.org/index.php?topic=68059.0
- Hacker News thread on the Space Race (Fiverr referrals anecdote), 15 October 2012: https://news.ycombinator.com/item?id=4657194
- Hacker News thread with the 2013 account-removal anecdote, 21 January 2014: https://news.ycombinator.com/item?id=7094491
- ReferralCandy, undated screenshots of the invite step in sign-up, 21 January 2014: https://www.referralcandy.com/blog/dropbox-referral-program-study/
