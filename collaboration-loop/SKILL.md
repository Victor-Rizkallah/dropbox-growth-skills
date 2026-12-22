---
name: collaboration-loop
description: Model and grow the loop where users share real work (files, folders, documents, boards, projects, links) with people who are not users yet and those people sign up to take part, with no reward, the channel behind a fifth of Dropbox's daily sign-ups in 2010. Computes new users per existing user per period, cycle time, a projection, what each rate needs for the loop to compound and a side-by-side with the referral loop, and refuses to read thin data. Then drafts account-wall options for what a recipient can do before signing up, an inventory of collaboration notifications that could carry a referral line, and an attribution plan that keeps collaboration sign-ups apart from referral sign-ups. Use this whenever the user asks about viral growth from sharing, invites to collaborate, guest access, share links, view-only versus sign-up walls, product-led growth through collaboration, why shared links bring no sign-ups, how to compare sharing with referrals, or mentions Dropbox shared folders.
---

# Collaboration loop

Some products grow because using them means sending work to someone else, and the someone else has to sign up to take part. That loop needs no reward and scales with usage, but it is easy to leave unmeasured and easy to break with the wrong account wall. This skill models the loop from the user's own share data, says when the data is too thin to read, and produces the account-wall options, the notification inventory and the attribution plan.

## What Dropbox actually did

1. **April 2010, Houston's deck.** 20% of daily sign-ups came from "shared folders, other viral features" and 35% from the referral programme. The rest, about 45% (our arithmetic), is not labelled on the slide. The deck credits growth from 100,000 users (September 2008) to 4,000,000 (January 2010) "mostly" to word of mouth and viral features.
2. **April 2011, Fortune.** 20% of new sign-ups were due to file-sharing features, a figure Fortune attributed to Houston, next to 30% from referrals.
3. **How a non-user met the product.** Someone shared a folder or a file link with them; joining a shared folder meant having an account. Houston, recalling on Sequoia's Crucible Moments podcast about fifteen years later, described the loop as starting when he uses Dropbox and shares a file with you. No description of the exact 2008 to 2012 invite flow could be read.
4. **No reward.** Dropbox's current help page says "Sharing a folder doesn't count as a referral." The recipient's reason to sign up was the work, not a bonus.
5. **The two loops were joined on purpose.** Ivan Kirigin, who worked on growth at Dropbox, said in 2013 that adding "P.S. Get extra space free" to transactional emails, such as the notice that someone joined your shared folder, was the biggest boost to referrals per unit of effort. No lift figure was published.
6. **Shared-folder flows were tested.** Houston's 2011 deck lists split-testing wins on the shared-folder and referral flows, and warns that the low-hanging fruit runs out quickly.
7. **Sharing was cheap to serve.** Bryan Schreier, a Sequoia investor, explained on the same podcast that deduplication stores a shared file once, so a file shared with ten people costs about a tenth of naive storage.
8. **2018.** The S-1 says users often share and collaborate with non-registered users, attracting new sign-ups, and lists shared links that work for anyone, including non-Dropbox users. It names sharing of content as an acquisition route alongside word-of-mouth and in-product referrals, with no figures.

## What the legend gets wrong

- **The sharing loop is left out.** Retellings give the referral programme all the credit. In April 2010 sharing and other viral features brought a fifth of daily sign-ups, and about 45% had no label at all.
- **"Shared folders drove 20%."** The slide says "shared folders, other viral features". The 20% is a bundle; the share from shared folders alone, links alone or the Public folder was never published.
- **"The other 45% was word of mouth."** It was unlabelled. Houston said in 2011 that word of mouth was something they could not measure. See `signup-source-ledger`.
- **Viral coefficients.** Dropbox never published a K, a cycle time, shares per user, or conversion per share for either loop. Case-study K figures have no source.
- **"3900%."** 4,000,000 over 100,000 is 40 times (our arithmetic): cumulative growth from every source, not a result of sharing or referrals.

## The mechanism

- **Collaboration makes sign-up necessary.** To edit or sync a shared folder the recipient needed an account. The invitation is useful in itself, comes from someone they work with, and arrives when they need it.
- **It scales with use, not with willingness to promote.** Every active collaborator sends, without being asked. A referral needs a user to decide to recommend; a share only needs them to do their work.
- **It reaches the right people.** Recipients already work with a user, so they are likelier than a stranger to need the product.
- **It depends on three things:** a product used for work with others (school projects, small teams); a share action that gives the recipient something they need; and an account wall placed after the value is visible, not before.
- **It is cheap if the shared object is stored once.** If serving a recipient costs as much as serving a new user, the loop still works but the free-user economics change.

## Fit check

| Condition | If it fails |
|---|---|
| Users send work to people outside the product as part of normal use | **Do not run this play.** A single-player product has no collaboration loop. Use `product-currency-referral` (or a two-sided referral paid in the product's unit, asked for when users hit a limit); it has its own precondition, evidence that users already recommend the product, so check that before moving on to it. |
| A recipient gets something they need from the share | If shares are notifications with no content, they are marketing; treat them as referrals. |
| Recipients would use the product for their own work | If recipients are clients, reviewers or viewers with no reason to create their own work in it, sign-ups from sharing add viewers, not users who share in turn, so the loop does not compound. Treat sharing as distribution, not a loop. The script cannot tell a client from a future user: a log of client sign-ups will come back "loop compounds on its own", which is false here. If the model is run at all, set `activated=yes` only for recipients who later shared work of their own, and otherwise report the counts and skip the verdict. |
| Some recipients are not users | If most recipients already have accounts (mature category, internal tool), the loop has little to convert. Look at `team-cluster-finder` (or find companies where several individuals already use the product and sell them a team plan). |
| You can log a share and tie a later sign-up to it | Build the share log first (the event list in `references/attribution-plan.md`). Without it the loop cannot be measured. |
| Recipients' organisations let them adopt the tool | Where a recipient's employer mandates a competitor, they will view but not join. Expect a low sign-up rate and say so. |

## What to get from the user

- Every way the product sends work to someone else (invite to a folder or project, share link, mention, export with a link), and what a recipient can do today without an account.
- A share log for at least the last 60 to 90 days, one row per recipient, in the format of `assets/example_shares.csv`. If there is no log, the funnel rates they have: share actions per active user per period, recipients per share, share of recipients who are not users, open or accept rate, sign-up rate, activation rate, days from a user's sign-up to first share, days from share to the recipient's sign-up, and how many shares those rates come from.
- Average active users over the same dates, and churn per period.
- Referral loop rates, if there is a referral programme: invites per active user per period, invite to sign-up, sign-up to activation, cycle days, how many invites the rates come from, and reward cost per completed referral.
- The list of notifications and emails the product sends about collaboration.
- How sign-ups are attributed today (codes, share IDs, UTM tags, survey).

Ask once, in one message. If the user cannot supply something, state the assumption you make in its place, mark it in the output, and carry on. Never stall. If they have no log and no counts, run the script on their best guesses without `--shares-observed`; it will label the result a planning figure.

## Procedure

1. **Map the share actions.** List every way work leaves the product toward another person. For each, record: what the recipient sees, what they can do without an account, where the account wall sits, and whether the share is logged with an ID. This map is the input to steps 4 to 6.

2. **Model the loop.** With a share log:

   ```
   python scripts/loop_model.py --events assets/example_shares.csv --active-users 600 --churn 0.04
   ```

   With rates instead of a log, pass `--shares-per-user --recipients-per-share --non-user-share --open-rate --signup-rate --activation-rate --days-to-first-share --days-share-to-signup`, plus `--shares-observed` for the number of share actions they were measured on.

   - `--active-users`: average active users over the log's dates. Shares per user per period are computed from it. A figure below the number of distinct sharers in a typical period is refused.
   - `--churn`: share of active users lost per period. Needed for a verdict.
   - `--period-days` (default 30) and `--periods` (default 6) set the period and the projection length.
   - Rates are fractions (0.35) or percentages with the sign ("35%"); a bare 35 is refused.
   - Add `--ref-invites-per-user --ref-signup-rate --ref-activation-rate --ref-cycle-days` (and optionally `--ref-invites-observed --ref-cost --currency`) for the side-by-side with the referral loop.

   The loop rate is new activated users per active user per period: shares per user x recipients per share x share not users x open rate x sign-up rate x activation rate. The cycle time is days to first share plus days from share to sign-up: it sets how soon the new users arrive and start sharing in turn, not how many each active user brings per period. The verdict comes from this fixed list:

   | Verdict | Meaning |
   |---|---|
   | too small to read | Fewer than 20 activated sign-ups behind the rates. No loop rate is printed; the script gives a rough count of shares that would be enough |
   | loop compounds on its own | Even the low end of the 90% range is above zero and above the share of users lost each period |
   | loop adds users but does not compound | Even the high end is below churn: the loop slows decline but the product needs other channels |
   | no loop measured | The loop rate is zero: nobody who was shared with signed up and became active. Check the share logging before treating it as a product fact |
   | cannot tell yet | The range straddles churn, or the log covers less than one period; collect more shares |
   | compounding not judged (no churn given) | Rates and projection printed, no judgement |

   The range comes from 90% Wilson intervals on the four conversion rates, multiplied end to end, which makes it wider than the true interval (conservative). Rates given without counts get no range and are labelled assumptions.

   For the example log the script prints: 540 shares by 263 sharers to 1,310 recipients over 90 days; 0.300 shares per user per 30 days; 2.43 recipients per share; 36.2% not users; 59.7% open; 26.1% sign up; 52.7% activate (39 of 74); a loop rate of 0.0217 per period (range 0.0132 to 0.0336); a 22-day cycle; and the verdict "loop adds users but does not compound" at 4% churn. Raising any one input by 20% takes the loop rate to 0.0260; on its own, share actions per user would need to pass 0.554 or the sign-up rate 48.3% to beat 4% churn, and the open rate cannot get there. The least certain rate is activation. The log was generated with non-user share 35%, open 60%, sign-up 25% and activation 55%, so a correct install recovers those within their intervals.

3. **Pick the lever on headroom and cost.** The loop rate is a plain product of its inputs, so an equal relative change in any input changes it equally; the script shows this (+20% each) and, for each input, the value it would need on its own to pass churn. It does not rank them, and no input is more important by arithmetic. Choose the lever on evidence of headroom, the gap between this rate and what the user's own best segment, best week or a tested variant already achieves, and on the cost of changing it. An input whose needed value is "not reachable" cannot carry the loop alone. The script also names the least certain rate; measure it before investing in it. Map the lever to work: shares per user (make sharing part of the core action, suggest collaborators); recipients per share (multi-recipient sharing); share not users (nothing to do, it is the market); open rate (the notification and the link preview); sign-up rate (the account wall, step 4); activation (the recipient's first run, which should open on the shared work).

4. **Write the account-wall options.** Read `references/account-wall.md`. For each share action, lay out the ladder from "everything without an account" to "nothing without an account", the trade-off at each rung, and the one change worth testing first.

5. **Inventory the collaboration notifications.** List every message the product sends to an existing user because of collaboration, and mark which could carry a one-line referral offer, Kirigin's best move per unit of effort:

   | Notification | Sent to | Trigger | Sends per month | Carries a referral line? | Draft line |
   |---|---|---|---|---|---|

   Only messages to existing users carry the line (someone joined your project, commented, opened your link). Never add it to the share invitation itself: that message goes to a non-user and carries the work, which is the stronger reason to join, and adding an offer can make it a commercial message under consent rules. If `product-currency-referral` is installed, use its placement and test rules; otherwise add the line to the three highest-volume notifications and hold out half of sends for four weeks.

6. **Write the attribution plan.** Read `references/attribution-plan.md`. It gives the event list, the rule for a sign-up that carries both a share token and a referral code, and the weekly report. Dropbox's 35% and 20% were separable because each route carried its own tracking; most teams merge them and cannot tell which loop works.

7. **Compare with the referral loop and decide.** If referral rates were given, read the side-by-side: new users per period, cycle time, reward cost, and the evidence behind each. The script reports "no material difference" when the two loop rates are within 10% of each other, their ranges overlap, or both rest on assumed rates; then decide on cost and on which loop the team can change. The cheaper loop per activated user gets the next unit of work unless its data is thin. State which loop the user's next quarter should go to and why, and do not add the two loops' users together unless attribution keeps them apart.

8. **Plan the test.** The first test is usually the account wall or the recipient's first run. Randomise per share, not per recipient, so everyone on one share sees the same thing. Primary metric: activated sign-ups per share sent. Guardrail: the sharer's shares in the next 30 days (a wall that annoys recipients makes sharers stop). Size it as a two-sided two-proportion test at 5% significance and 80% power: shares per arm is about 16 x p x (1 - p) / (p x d) squared, for baseline rate p and relative lift d. At p = 0.07 activated sign-ups per share and d = 0.2, that is about 5,300 shares per arm (the example log has 39 activated sign-ups from 540 shares, about 0.07). If the user cannot reach that in eight weeks, test a bigger change: the sample falls with the square of the lift, so bundle several changes into one test aimed at a 40% lift (a quarter of the sample), or pool over a longer period if nothing else changes meanwhile.

   If even that is many times the product's volume (for example 17,400 shares per arm against 670 shares a month), say plainly that no test is possible at this volume. Make the change and read it before and after over equal periods, stating the weakness: anything else that moved in those weeks (season, a launch, a campaign) is mixed into the result.

## Output template

```
# Collaboration loop: <product>

## Verdict
<loop rate per period with its range, cycle time, the script's verdict, and the one lever to work on next>

## Share actions
| Share action | Recipient sees | Without an account they can | Wall at | Logged with ID? |

## Loop model
<script output: rates table, loop rate, projection, inputs and the compounding line>

## Account-wall options
<per share action: the ladder, the trade-off, the change to test first>

## Notification inventory
| Notification | Sent to | Trigger | Sends per month | Referral line? | Draft |

## Attribution plan
<events, the precedence rule, the weekly report>

## Collaboration and referral side by side
<script table, the decision and why>

## Test
| Change | Unit of randomisation | Primary metric | Guardrail | Sample per arm | Run length | Counts as failure |

## Assumptions
<every assumed input, marked, with how to replace it>
```

The test counts as a failure if activated sign-ups per share do not rise at the planned sample, or if the sharer's 30-day share rate falls by more than the margin agreed before launch.

## Guardrails

- **The recipient is not your user yet.** Send them only the share the user asked to send, from or on behalf of that user, with the user's name. No follow-up marketing to recipients who did not sign up unless local consent rules allow it.
- **No reward for sharing.** Paying users to share turns collaboration into referral spam and invites fake recipients. Dropbox kept the two separate.
- **Respect the sharer's privacy settings.** A wall change must not expose shared content more widely than the sharer chose. Open-link defaults are a security decision, not only a growth one.
- **Report honestly.** A share of sign-ups is not growth caused by the loop, a bundle (Dropbox's 20%) cannot be split after the fact, and an unlabelled remainder is unknown, not word of mouth.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `product-currency-referral`: a two-sided referral paid in the product's own unit, sized against the free and paid plans, capped, paid on install or first use, and asked for when a user hits a limit.
- `signup-source-ledger`: count sign-ups by fixed source categories, including in-product share, and never relabel unknown as word of mouth.
- `activation-event-finder`: find the early action that predicts retention, which is the activation step in this loop.
- `team-cluster-finder`: when recipients already use the product, find companies with several individual users and sell them a team plan.
- `free-plan-economics`: what a free user costs, which sets how much a recipient who signs up is worth.

## Sources

- Drew Houston, "Startup Lessons Learned" deck, April 2010 (35%, 20%, 100,000 to 4,000,000): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Drew Houston, "Startup Lessons Learned 2011" deck (split-testing wins on shared-folder and referral flows): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-2011/9757230
- JP Mangalindan, Fortune, "Dropbox: 25 million users and counting", 18 April 2011: https://fortune.com/2011/04/18/dropbox-25-million-users-and-counting/
- Sequoia, Crucible Moments, "Dropbox ft. Drew Houston" (Houston and Schreier recalling; released January 2025): https://www.sequoiacap.com/podcast/crucible-moments-dropbox/
- Ivan Kirigin, "Growing a Monetized User Base", Growth Hacker Conference, November 2013: https://www.slideshare.net/slideshow/ivan-kirigin-growth-hacker-confernce-2013-standalone/28397162
- Dropbox Help, "How to refer friends to Dropbox", current terms (page dated 2026): https://help.dropbox.com/space/earn-space-referring-friends
- Dropbox Form S-1, 23 February 2018: https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
- Andrew Warner, Mixergy interview with Drew Houston, 21 December 2011 (word of mouth not measurable): https://mixergy.com/interviews/drew-houston-dropbox-interview/
