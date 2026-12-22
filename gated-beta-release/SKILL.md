---
name: gated-beta-release
description: Run a waitlist and invite-only beta the way Dropbox did from 2007 to September 2008, releasing the list in batches sized to what the product and support can absorb, turning each batch into a news moment with its own capped code, measuring every code by the users it activates rather than by volume, and deciding in advance what early users keep and when to open fully. Includes a script that plans the week-by-week batch schedule with sensitivity to join and activation rates, and reads invite-code results with a minimum-sample rule. Use this whenever the user has a waiting list, an early access or private beta, invite codes, a closed beta, a Gmail-style invite system, asks how big each batch should be, when to let everyone in, how to grandfather beta users, which launch partner or community sent the best users, or whether a waitlist is worth having at all.
---

# Gated beta release

A waiting list is a queue you control. This skill turns it into a release plan: batch sizes and dates set by capacity, one capped code per venue and per batch so each source is measured, a rule for what early users keep, and the conditions for opening the doors. It reads the codes afterwards by activated users, never by volume alone.

## What Dropbox actually did

1. **Batches from the start (2007).** Dropbox's Y Combinator application, written around April 2007, says the beta was already in people's hands and "I add batches of people every few days".
2. **Venue drops (January to March 2008).** On 16 January 2008 Drew Houston wrote on Hacker News that "news.yc beta invites" were coming soon. On 11 March 2008 the wider invite-only beta opened with capped codes per venue: 200 invitations for TechCrunch readers, 200 on GigaOM's code om200, and 50 for Hacker News readers on yc50. Beta accounts came with 5GB free.
3. **Visible expiry.** Codes ran out in public. A GigaOM commenter reported om200 gone about three and a half hours after the post (our arithmetic from the timestamps), and the threads filled with requests for invites.
4. **Blog drops with named codes.** On 25 June 2008 the Dropbox blog released a batch on the code springclean and said the previous batch "ran out within 30 minutes".
5. **A capture step behind every exposure.** The 2010 slides: "Simple landing page: capture interest/email address".
6. **Gradual release, with pass-along invites.** Houston in 2011: "Over that summer we invited more and more people in", and people let in could invite others. TechCrunch's summary of a 2011 interview calls it "a Gmail style closed beta" kept closed to avoid testing a buggy product on all 75,000 at once. Houston said in 2011 he wanted it bulletproof first because people were trusting it with their most important files.
7. **Resale.** Houston said in 2011 that invite codes were sold on eBay. No other evidence of this was found.
8. **Public launch, 11 September 2008.** The launch post: no invite needed; nearly 200,000 people on the waiting list; "tens of thousands of people" had tried Dropbox; free 2GB accounts "will always be free"; beta users keep the space they had (5GB, against 2GB for new free accounts); a paid 50GB plan the following week at 9.99 dollars a month or 99.99 dollars a year. Houston's 2010 slide gives 100,000 registered users in September 2008.
9. **Duration.** About 17 months from the first beta users (spring 2007) to the public launch, of which the broad invite-only phase from 11 March to 11 September 2008 lasted six months (our arithmetic).

## What the legend gets wrong

- **No waitlist conversion rate can be computed from Dropbox's published numbers.** The list reached nearly 200,000. Registered users at launch were about 100,000, and "tens of thousands" had tried the product. These count different things: invited friends may never have been on the list, and list members may never have registered. Dropbox never published a conversion figure. Any "Dropbox converted X% of its waitlist" is made up.
- **"75,000 on the waitlist became 75,000 users."** 75,000 was the list after one day in March 2008. It kept growing to nearly 200,000.
- **"The private beta started in March 2008."** TechCrunch said Dropbox "officially" entered private beta that day, but users had been in since 2007, and GigaOM's same-day post called it a public beta. The wording was inconsistent at the time.
- **"The gate was scarcity marketing."** Houston's stated reason was reliability: people were trusting a beta with their files. The scarcity effects (visible expiry, people begging for invites) came with it.

## The mechanism

- **Reliability first.** A single data-loss story could sink a file-sync product; Houston's 2010 competitor slide quotes a support-forum post about files turned into 0-byte files. Gating keeps the number of people exposed to a new failure small, and the batch size grows only as fast as reliability is proven.
- **Repeated news moments.** Each capped, named drop is a reason to post somewhere new. One launch day becomes a season of small launches.
- **Attribution by code.** A code per venue and per batch shows which sources send people who stay.
- **A pre-launch referral channel.** Letting admitted users invite others turns the queue into word of mouth before any formal referral programme exists. It also bypasses the queue, so it must count against capacity.
- **Grandfathering keeps the promoters.** Beta users who kept their extra space at launch had no reason to turn on the company that had made them wait.

It depended on: a product useful to one person on day one; no equivalent free product one click away; people visibly asking for invites; and a team that could fix what each batch found before the next one.

## Fit check

| Condition | If it fails |
|---|---|
| The product is useful to a single user on day one | Products that need the user's friends or colleagues to be there (messaging, multiplayer, team tools sold to individuals) frustrate the one person admitted. **Do not gate individuals.** Admit whole groups (a team, a class, a friend circle) per batch, or do not gate. To plan group batches, make the group the unit everywhere: the list is groups waiting, capacity is new active groups per week, and both rates are measured per group. |
| No equivalent free substitute is one click away | Scarcity sends people to the substitute, not to the queue. **Do not run a long gate.** Open, and compete on the product. |
| There is a real capacity limit: reliability, support, onboarding, cost per user, supply | If the product could take everyone today without risk, a gate only delays revenue and learning. Open now; use `community-launch-bundle` for the launch moment (fallback: one day, several venues, one code per venue). |
| People ask for access unprompted (requests in replies, inbound emails, list growth without promotion) | A gate on a product nobody is asking for kills momentum. Shorten the gate to weeks, not months. |
| The team can act on what each batch finds before the next | Then batches teach nothing. Slow the cadence until it can. |

**Do not run this play** if the product is useless alone on day one or if an equivalent free product is one click away. Do instead: open with a launch moment (`community-launch-bundle`), or for group products admit whole groups at once.

## What to get from the user

- Waiting list size, and weekly list growth over the last month.
- Capacity: new active users per week the product, infrastructure and support can absorb, and what the scarce thing is. If unknown, ask what broke or slowed down last time, and at what volume. If the limit is something each newcomer uses whether or not they stay (a tutor's time, an onboarding call, a device), capacity is counted in joiners, not active users.
- Invite-to-join and join-to-active rates from any batch so far, with the counts behind them.
- Whether admitted users can invite others, how many invites each gets, and the acceptance rate.
- The date of the first (or next) batch and any public launch date already promised.
- What beta users get now that the public will not (quota, price, features, support).
- If codes have been used: one row per code with venue, cap, released and exhausted times, redeemed and activated.

Ask for all of it once, in one message. If something is missing, make a stated assumption, mark it "Assumed" in the output, and carry on. Never stall the plan waiting for an answer.

## Procedure

1. **Run the fit check.** If the product fails either of the first two rows, say so first and give the alternative. Stop there unless the user wants the plan anyway, in which case mark the risk at the top of the output.

2. **Define "active".** One action within a fixed window after joining that shows real use (for a sync tool: a file synced from two devices within 7 days). Use the same definition for every batch and code. If the user has none, use `activation-event-finder` (fallback: pick the earliest action that most retained users took and few of those who left did, and state it as an assumption).

3. **Plan the batches.**

   ```
   python scripts/release_plan.py plan --waitlist 18000 --capacity 1500 --invite-join 0.55 --join-active 0.60 --pass-along 2 --pass-accept 0.30 --list-growth 600 --start 2027-01-11 --max-weeks 26
   ```

   - `--waitlist`: people on the list now.
   - `--capacity`: new **active** users per week the product can absorb. The script works back from it to invites.
   - `--capacity-on joins`: add this when every person who joins uses the scarce resource, active or not (a first tutoring session, an onboarding call, a shipped device). Capacity then means new joiners per week. Without it the plan fills capacity with active users only and admits far more joiners than that: at 53% join to active, 300 active users means about 565 joiners. If people admitted in earlier weeks keep using the same resource, subtract their ongoing load from capacity before entering it.
   - `--invite-join`, `--join-active`: the two rates, as fractions (0.55) or with a percent sign (55%). A bare 55 is refused. If the rates come from a pilot, give the counts instead (`--invite-join 228/400 --join-active 121/228`): the script then prints each rate's interval and what the plan looks like at both ends of it.
   - `--pass-along`, `--pass-accept`: invites each joined user can pass on and the share accepted. Pass-along users arrive a week later and use capacity first; the list fills what is left.
   - `--list-growth`: new list sign-ups per week while gated.
   - `--start`, `--max-weeks`: first batch date and horizon.

   Reading the output:
   - **Batch schedule.** Invites to send from the list each week, expected joins from the list and from pass-along, new active users, capacity used and the list left.
   - **When the list runs out.** The exhaustion week, or that it never runs out at this capacity, with the capacity needed to clear it within the horizon.
   - **Pass-along warning.** If each joined user brings one or more joined users, the pass-along chain grows on its own and squeezes the list out. Cap invites per user as the script says.
   - **Sensitivity.** The exhaustion week across a grid of the two rates, and which rate the plan is most sensitive to. Lower rates exhaust the list sooner, because more invites are needed for the same active users.
   - **Re-measure after the first batch.** The interval the first batch will give on each rate. Re-run with measured rates before sizing the second batch. Below 30 people a rate is reported as too small to read.

   With the example inputs above the script prints a first batch of 4,545 invites (no pass-along users yet), then 1,818 a week once pass-along users take 900 of the 1,500 slots, and the list exhausted in week 13 (batch of 2027-04-05). The grid shows week 13 at the base rates, week 4 if join to active is half the assumption, and the plan equally sensitive to both rates.

4. **Turn batches into drops.** Split each week's invites into one or more named drops, each with its own code, cap and venue: a community, a newsletter, a partner, the blog. Name codes so the venue and cap are readable (Dropbox's om200 and yc50). Post each drop where its venue is, say when it runs out, and never top up a spent code: a new allocation gets a new code. Keep a code table from day one with the columns the `codes` command reads.

5. **Write the grandfathering rule before the first batch.** State what early users keep at public launch, for how long, and what they never lose. Dropbox's rule: beta users kept their space (5GB, against 2GB for new free accounts). Defaults:
   - Never take away anything a beta user has used: quota, a feature, a price.
   - If the public offer is better than the beta's, upgrade beta users automatically.
   - Anything temporary is labelled temporary from the first invite, with its end date.
   - Publish the rule with the first batch, not at launch.

6. **Read the codes after each round.**

   ```
   python scripts/release_plan.py codes assets/example_codes.csv
   ```

   `assets/example_codes.csv` is a made-up field-service notes app with seven codes. For each code the script gives redemption rate (redeemed over cap), time to exhaust, activation rate with a 95% interval, activated per 100 invites, and a verdict from a fixed list:

   | Verdict | Meaning |
   |---|---|
   | higher activation than the rest | Its activation rate beats all other codes pooled, after a Bonferroni adjustment for the number of codes compared |
   | lower activation than the rest | The same test, in the other direction |
   | no clear difference | Not distinguishable from the rest |
   | too small to read | Fewer than 30 redemptions; no rate is quoted |

   Codes are ranked by activated users; the last column gives each code's rank by volume so the two can be compared. For the example the script ranks blog1 first (152 activated), flags fw200 (Fieldwork forum, 118 of 200, 59%) as higher than the rest and tl300 (the press code, 84 of 300, 28%) as lower, both with adjusted p < 0.001, and marks pod50 (19 redeemed) too small to read. The press code is third by volume and fourth by activated users.

   Give the next round's caps first to codes with the verdict "higher activation than the rest". Among the rest, prefer the most activated users per 100 invites. Never rank by how fast a code ran out.

7. **Decide when to open fully.** Open when all of these hold, and say which ones fail if not:
   - the list as it stands fits in one week's invites (the script's exhaustion week), or the user accepts opening with a backlog;
   - the error or incident rate stayed at or below the target across the last three batches while batch size grew;
   - support contacts per new active user are flat or falling across the last three batches;
   - activation in the latest batches is within the interval of the earlier ones (later list members are not much worse);
   - the grandfathering rule is published;
   - the launch moment is ready (`community-launch-bundle`; fallback: one day, several venues, one code per venue, capture page tested at five times expected load).

8. **Write the waitlist conversion honestly.** Report invited, joined and active per batch from your own counts. Do not quote a list-to-user conversion rate for Dropbox or any other company as a benchmark; none was published.

## Output template

```
# Gated release plan: <product>

## Fit
Pass or fail on each fit-check row; the risk at the top if the user proceeds anyway.

## Definition of active
The action, the window.

## Batch schedule
Script table; first batch date; exhaustion week or "never at this capacity" and the capacity needed.

## Drops and codes
| Week | Drop name | Venue | Code | Cap | Release time |

## Grandfathering rule
What early users keep, for how long, what they never lose, when it is published.

## Code read-out (after each round)
Script table; the venues getting the next caps and why.

## Conditions for opening fully
Each condition, met or not, with the evidence.

## How the next batch will be judged
Measured by: invite-to-join and join-to-active rates against the plan, incident rate, support contacts per new active user.
Failure looks like: either rate below the lower end of the plan's sensitivity row for the current week, or an incident rate above target. Then hold batch size, fix, and re-run the plan.

## Assumptions
Every input that was assumed, marked so the user can correct it.
```

## Guardrails

- **Honest scarcity.** The cap is real and the reason for it is stated. No fake counters, no "only 3 left" that resets.
- **Codes are not for sale.** Say so in the terms; expect resale anyway (Houston recalled codes on eBay) and make codes single-use or per-person if it matters.
- **Children and other protected groups.** If the product is for children, or the list is built from school or family details, the person on the list is the parent or guardian, consent rules for children's data apply before anything else is collected, and invites pass between adults only. Check the rules in each market before the first batch.
- **Waitlist data.** Collect an email and the source, nothing more. Say what the list is for and let people leave it. Delete people who ask, and do not move the list to marketing use they did not agree to.
- **Pass-along invites.** Admitted users invite people they know, one by one. No contact-book upload without each recipient's consent where the law requires it, and no auto-sending.
- **Promises to early users.** Write the grandfathering rule down and keep it. Changing it after launch breaks trust with the people who promoted the product.
- **Do not invent a benchmark.** No waitlist conversion rate from Dropbox's figures.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `community-launch-bundle`: one launch day across several communities and press outlets, a demo made for one audience, a capped code per venue, and a read-out that credits no venue without its own code.
- `activation-event-finder`: find the early action that predicts retention; use it as the definition of "active" for every batch.
- `product-currency-referral`: when the beta opens, replace pass-along invites with a two-sided referral paid in the product's own unit.
- `signup-source-ledger`: record every sign-up's source, with "unknown" kept as unknown.

## Sources

- Dropbox's Y Combinator application, Summer 2007, published by Y Combinator: https://www.ycombinator.com/apply/dropbox
- Drew Houston, Hacker News comment, 16 January 2008: https://news.ycombinator.com/item?id=99497
- Mark Hendrickson, TechCrunch, 11 March 2008: https://techcrunch.com/2008/03/11/dropbox-the-online-storage-solution-weve-been-waiting-for/
- Om Malik, GigaOM, 11 March 2008, with reader comments: https://om.co/gigaom/drop-it-like-its-drop-box/
- Hacker News thread "Dropbox launches (YC summer 07)", 11 March 2008: https://news.ycombinator.com/item?id=134405
- Jon Ying, Dropbox blog, "Some spring cleaning", 25 June 2008: https://blog.dropbox.com/topics/company/some-spring-cleaning
- Drew Houston, Dropbox blog, public launch post, 11 September 2008: https://blog.dropbox.com/topics/company/dropbox-launches-to-the-public
- Drew Houston, Startup Lessons Learned slides, April 2010: https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- TechCrunch, Founder Stories write-up of a Houston interview, 1 November 2011: https://techcrunch.com/2011/11/01/founder-storie-how-dropbox-got-its-first-10-million-users/
- Andrew Warner, Mixergy interview with Drew Houston, 21 December 2011: https://mixergy.com/interviews/drew-houston-dropbox-interview/
