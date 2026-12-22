---
name: activation-event-finder
description: Find the early action that predicts whether a new user sticks, fix the first run by watching five people try it, and pay rewards only when users reach that action, following how Dropbox ran its first install tests, its Get Started checklist and its activation-gated bonuses. Includes a script that ranks candidate events from an event export with corrected intervals, checks whether a link is just keen users doing everything more, and refuses to name a winner from noise or a small sample. Use this whenever the user asks what their activation metric or aha moment should be, why new users churn in the first week, which onboarding step matters, how to define an activated user, what belongs in an onboarding checklist, whether to reward onboarding steps or gate a partner bonus, or shares a product analytics or event export and asks what predicts retention; also when someone quotes Facebook's 7 friends in 10 days or Dropbox's one file in one folder.
---

# Activation event finder

Three things, in this order: the early action that best separates users who stay from users who leave, found in the user's own data and labelled honestly as a correlation; a five-person first-run test that finds what stops people reaching it; and a reward design that pays only when a user reaches it. The deliverable is an activation definition, a ranked evidence table, a test kit with a failure log, the experiment that would show the action causes retention, and reward rules with a cost estimate.

## What Dropbox actually did

1. **The first usability test found the product was invisible.** In a text reproduced by Ben Brooks on 28 April 2011, Drew Houston recalled bringing "a handful of people off the street (literally)" for Dropbox's first usability tests. Most had trouble getting through the installer. "Zero of the five people" noticed the tray icon where Dropbox lived after install, and more than one tried to click on screenshots in the product tour. The original venue of the text is not named and the test is not dated.
2. **The fixes were crude and visual.** Houston lists a very large blue bouncing arrow pointing at the tray icon during install, and recoloured tour screenshots so they were not mistaken for real windows.
3. **Onboarding was optimised early, by entry path.** Houston's April 2010 deck credits Sean Ellis with "landing page/signup flow optimizations" (slide 30), and the 2011 deck reports early wins on shared-folder and referral flows (slide 13). Ellis said in 2018 that early experiments were around onboarding, based on working out why people gave up, and were run separately for each way in: a shared file, a shared folder, the home page.
4. **A Get Started checklist paid on completion.** CBS MoneyWatch reported in August 2010 an extra 250 MB for completing five of six "startup" steps, and a March 2011 forum post gives the same rule. Dropbox's own guide to free space (21 November 2011) confirms the tour and the 250 MB. The step names could not be recovered from any readable source.
5. **Partner bonuses were gated on the checklist.** The Samsung Galaxy Note II and Galaxy Camera offer of 30 August 2012 gave 50 GB for two years, but only after buying the device and completing the get-started guide, per the press release reproduced by Engadget. Ivan Kirigin, who worked on growth at Dropbox, said in November 2013 that the tie to the tour meant only engaged users got the bonus.
6. **A campus contest weighted completion above sign-up.** In the Great Dropbox Space Race (announced 15 October 2012, eight weeks), a school earned 1 point for each student who signed up and installed Dropbox and 2 points for each who completed the Get Started guide. Dropbox reported "millions of students from over 6,000 schools" taking part (11 December 2012).
7. **A habit got a reward ladder.** Camera Upload (Android, 23 February 2012; iPhone and iPad, 21 June 2012) paid 500 MB for the first automatic upload, then 500 MB for each further 500 MB uploaded, up to 3 GB per account. Dropbox's stated aim was to help people start saving their photos. The beta cap had been higher, reported as 5 GB.
8. **Retention predictors were a stated method, not a published number.** Jean-Denis Greze's Dropbox growth slides (undated, probably 2014) say to find the highest predictors of retention and that signing up is not being active. The example they give is Facebook's "7 friends in 10 days", not a Dropbox figure.

## What the legend gets wrong

- **"Dropbox's activation metric was one file in one folder on one device."** No source traces it to Dropbox: no employee, talk or post. Sites that repeat it disagree on the wording. Dropbox never published its activation definition, and no activation or retention rate from 2007 to 2014 was found. Do not cite it as Dropbox's; find your own.
- **The arrow story is told from memory.** It is blue in the 2011 text and, per a search snippet of a 2012 Stanford talk transcript that could not be opened, green. Recruiting testers on Craigslist for 40 dollars each appears only in an article that failed to load, and the often-quoted 50 dollars has no source at all.
- **No effect was ever published.** Dropbox never published the effect of the arrow, the tour changes, the checklist reward, the Samsung gate or the Camera Upload bonus. These are mechanics to copy, not results to expect.
- **"Gate rewards on activation" is our reading.** Dropbox paid on checklist completion and on use of a feature. Whether those steps were the ones that predicted retention at Dropbox is not public.

## The mechanism

- **The install was the activation funnel.** For a desktop product, value arrives only after install and the first file lands in the folder. The test showed users failing before any value, at a step (finding the icon) no dashboard would have named well. Five people were enough because the failure was total.
- **An early action predicts retention when it is the moment value is delivered or a habit starts.** It is useful only if many users can be moved toward it. An action only the keenest users take describes them; it is not a lever.
- **Keen users do everything more.** Anyone who arrives meaning to adopt the product clicks more of everything, so every frequent action looks predictive. The test of a candidate is whether it still separates stayers from leavers among equally active users, and in the end whether pushing users toward it moves retention.
- **Paying on the action, not the sign-up, buys the behaviour that matters.** The reward was storage, valuable only to someone who uses the product, which limited reward-seekers. Amounts scaled with the value of the act: 250 MB for activation, up to 3 GB for a habit that fills storage.
- **Conditions it depended on:** a product with repeat use to retain, an early action users choose, a reward in the product's own unit that is cheap to give, and enough users to tell a real gap from noise.

## Fit check

| Condition | If not |
|---|---|
| The product has repeat use, and the leak is after sign-up (people join, then stop) | **Do not run this play.** If the leak is before sign-up, work on acquisition first (`signup-source-ledger` to see where sign-ups come from; fallback: count sign-ups by source for the last eight weeks and find the one that moved). |
| Event-level data: user id, event name, time, sign-up time | Run only the five-person test now, and instrument the steps it finds. |
| Enough sign-ups with a complete retention window: roughly a few hundred to 2,000, depending on retention (the script computes the real figure) | Below 200 users, or 25 retained or 25 not retained, the script says "Too small to read" and gives the number needed and how many weeks of sign-ups that is. Run the five-person test, which needs no volume. |
| The user can change the first run and ship an experiment | The analysis is still worth doing, but say plainly it ends in a hypothesis nobody can test. |
| A reward, if planned, can be paid in the product's own unit | **Do not pay cash-like or resellable rewards for onboarding steps.** Use the checklist without a reward, or see `product-currency-referral` (fallback: pay in extra capacity or credits that only a user can use; time on a paid plan is a discount, so judge it as cash). |

## What to get from the user

- What the product does, what a user's first value moment is in their own words, and whether there is an install, an empty state, or a need for other people.
- An event export: one row per event with user id, event name and timestamp, plus sign-up as an event or a column. Ask them to drop system events (emails sent, notifications, background syncs) or name them, so they can be passed to `--exclude-events`.
- What counts as still using the product, and when: any event, or only core events, in which later window. Weekly products: weeks 5 to 8 after sign-up. Monthly ones: months 2 to 3.
- How long new users typically take to do the core thing once (sets the early window).
- Any planned reward or partner bonus, its unit and its cost per unit.
- Who five test participants could be, and whether the team can watch sessions live.

Ask for all of this once, in one message. If the user cannot supply something, state the assumption you are making (for example "early window 7 days, retained means any event in days 28 to 56"), mark it in the output under Assumptions, and carry on. Never stall waiting for data you can work around.

## Procedure

1. **Fix the windows before looking at results.** Choose the early window (default 7 days: long enough for most retained users to do the core thing once) and the retention window (default days 28 to 56). The retention window must start after the early window ends; the script refuses otherwise. Prefer counting only core events toward retention (`--retain-events`), since logins and notification opens inflate it, and name every system event in `--exclude-events`. Write these down first: changing them after seeing the table is choosing the answer.

2. **Run the finder.**

   ```
   python scripts/activation_finder.py assets/example_events.csv --early-days 7 --retain-from 28 --retain-to 56
   ```

   - `events` (positional): CSV with `user_id,event,timestamp`. Timestamps in ISO 8601. Column names can be changed with `--user-col`, `--event-col`, `--time-col`.
   - `--signup-event` (default `signup`) names the sign-up event; `--signup-col` instead names a column holding each user's sign-up time.
   - `--early-days`: candidate actions are counted in this many days after sign-up.
   - `--retain-from`, `--retain-to`: retained means any event (or any of `--retain-events`) in that window. Users whose window is not yet over at the end of the export are excluded and counted; if none is left, the script refuses and says to export a longer period or shorten the windows.
   - `--exclude-events`: comma-separated system events (emails or notifications sent, background syncs), left out of the candidates, the activity totals and the retention definition. Names in this flag and in `--retain-events` must match the file exactly; unknown names are refused with the list of names found. Above 85% base retention the script warns that a system event is probably being counted as the user coming back.
   - `--retained-file`: a CSV `user_id,retained` (1/0, true/false, yes/no) to use a flag you already have, such as "still paying at day 60", instead of activity.
   - `--thresholds` (default `1,2,3,5`): each event is tried as "did it at least k times".
   - `--min-reach` (default 0.10): the smallest share of users who must reach an event for it to be named.
   - `--min-group` (default 50): users needed on each side of a candidate for it to be read.
   - `--as-of`: the date the export ends, if not the latest timestamp.

   `assets/example_events.csv` is an invented job-tracking app for small building contractors, 1,200 sign-ups from January to April 2026. It has one planted activation event, `sent_quote` (sending a client quote from the app raises retention directly), and one planted decoy, `viewed_schedule`, which heavy users open many times. Every heavy-user event in the file scales with how keen the user is; `viewed_schedule` scales most, so it has the largest raw gap. The script should print:

   - Verdict **Candidate found**: `sent_quote` at least once in the first 7 days.
   - 974 users with a complete window, 302 retained (31.0%), 226 excluded because their window was not over; about 77 sign-ups a week.
   - `sent_quote >= 1`: reach 41.3%, retention 47.8% if reached against 19.2% if not, gap +28.5 points (+18.1 to +38.9), adjusted gap +21.5 (+11.0 to +32.0), score 2.66.
   - `sent_quote >= 2` is also a candidate, but its adjusted gap's lower end is barely above zero (score "< 0.01"), and the script notes that it only just survives.
   - `viewed_schedule >= 5`: gap +26.4 raw, +2.4 once activity is equal, status "not clear once activity is equal". It is named as the largest raw gap that fails the check. `created_job >= 5` has a larger raw gap (+32.7, reach 6.7%) but its activity check was not possible, so it ranks below every row that clears the raw bar and was checked, and is named as the largest raw gap that is not a candidate.
   - The sensitivity table shows the same top candidate for early windows of 4, 7 and 14 days.

3. **Read the verdict.** The script uses this fixed list:

   | Verdict | Meaning | What to do |
   |---|---|---|
   | Candidate found | An event clears the corrected bar, survives the activity check, and is reached by at least `--min-reach` of users | Adopt it as the working definition and test it (step 6) |
   | Only rare events clear the bar | What separates stayers is done by too few users to be a step most can take | Look at what those users did before it; that earlier step may be the lever |
   | Links do not survive the activity check | Events predict retention only as part of overall activity | No activation event yet. Run the five-person test; look for a missing core action |
   | Activity check not possible | Some events clear the bar but too few users have an equally active counterpart | Treat as signs of keen users until an experiment says otherwise |
   | No event clears the bar | Nothing separates stayers from leavers after correction | Report the "users needed" line; absence of a link at this size is not proof of none |
   | Too small to read | Fewer than 200 users, or fewer than 25 retained or 25 not retained | Do not rank. Give the user the number of users needed and the weeks of sign-ups it represents, and run the five-person test. If there are 200 users or more and the script says "Cannot rank: the retention definition does not separate users" (almost everyone, or almost nobody, counts as retained), the fix is the retention definition (`--exclude-events`, `--retain-events`, the window), not more users |

   Statuses in the table, in ranking order: candidate; too rare to define activation; not clear once activity is equal; activity check not possible; linked to lower retention; no clear link; too small to read.

   **How the numbers work.** Gaps are retention if reached minus retention if not, in percentage points, with intervals that hold simultaneously at 99% across every candidate read (Bonferroni), so pure noise names a candidate at most 1% of the time. The adjusted gap compares users with the same total number of early events, pooled across totals (Mantel-Haenszel risk difference). Precision is the share of users who reached it that were retained; recall is the share of retained users who reached it.

   **Why the ranking favours reachable events.** Score = reach x (1 - reach) x the lower end of the adjusted gap. Reach x (1 - reach) x gap is the covariance between doing the action and being retained: zero for an action nobody does and for one everybody does. An action 5% of users reach with a 40-point gap scores 0.05 x 0.95 x 40 = 1.9; one 50% reach with a 15-point gap scores 3.75. The first describes the keenest users and leaves 95% of users to be pushed toward something they show no sign of doing; the second is a step ordinary users already take. Using the lower end of the interval penalises small groups, which are mostly rare events.

4. **Write the definition.** "Activated = `<event>` at least k times within N days of sign-up." Check it is an action the product can push someone toward (not a state like "has a profile photo"), that it happens after the value moment rather than after the user has already decided to stay, and that recall is not tiny. If two thresholds of the same event both qualify, take the lower one unless the higher one has clearly better precision at similar score.

5. **Run the five-person first-run test.** Follow `references/first-run-test-kit.md`: recruit five people who match the target user and have never seen the product, give them the script, and log every failure on the way to the candidate action. Each failure becomes an instrumented funnel step. Rerun the finder once the new events have collected a full window of data.

6. **Design the test of cause.** Randomise new users between the current first run and one that pushes toward the candidate (a prompt, a default, a removed step, a template that does it for them). Primary metric: retention on the same definition used here. Also track reach of the event in each arm, to confirm the push worked. Size it from the expected retention change, which is roughly the reach increase times the adjusted gap: per arm, n = (1.96 + 0.84)^2 x 2 x r(1 - r) / change^2 for 95% confidence and 80% power, where r is base retention. In the example, a prompt that lifts reach from 41% to 51% would be expected to lift retention by about 0.10 x 21.5 = 2.15 points (our arithmetic), which needs about 7,300 users per arm at 31% retention. That is why the push should be strong: a bigger reach change needs far fewer users. Run length = (users needed in total / new sign-ups per week) weeks, plus the retention window; the script prints sign-ups per week. In the example, 14,600 users at about 77 a week is about 190 weeks plus 8: nearly four years (our arithmetic). When the run length is longer than about a quarter, say so and offer the options: a stronger intervention that moves reach more (the needed sample falls with the square of the change); a shorter retention window used as a proxy, stated as a proxy; or a before/after read of all sign-ups, stating that anything else that changed in the same period will be mixed into it. Failure: reach rises in the treatment arm but retention does not move beyond the interval; the action was a marker of keen users.

7. **Gate rewards on the action.** Only after step 6, or explicitly labelled as a bet before it. Follow `references/activation-gated-rewards.md`: what triggers the reward, the reward unit and size, caps, fraud checks, a holdout, and the cost per extra retained user.

8. **Set the weekly read.** Share of each week's sign-ups activated within N days, retention of activated and not-activated users, and each instrumented first-run step's completion. Rerun the finder each quarter; activation drifts as the product and its users change.

## Output template

```
# Activation plan: <product>

## Verdict
<one line: the working activation definition, or why there is none yet>

## Windows and data
Early window, retention definition and window, users counted and excluded, export dates.

## Evidence
<the script's ranked table, top rows> 
The decoy: the largest raw gap that failed the activity check, and what that means.
Sensitivity: does the answer change with the early window or minimum reach?

## Activation definition
"Activated = <event> at least <k> times within <N> days of sign-up."
Reach today: x%. Retained if activated: y%; if not: z%. Correlation only.

## First-run test
Participants, script, failure log, each failure mapped to a new funnel event.

## Experiment to test cause
Treatment, control, primary metric, reach check, sample per arm, run length
(users needed in total / new sign-ups per week, plus the retention window);
if over about a quarter, the option chosen and its weakness.
Success: retention in treatment above control by at least <change>, interval excluding zero.
Failure: reach rises, retention does not.

## Reward design (if any)
Trigger, unit, size, cap, fraud checks, holdout, cost per extra retained user.

## Weekly read
Metrics, owner, cadence.

## Assumptions
Every input assumed for lack of data, so the user can correct it.
```

## Guardrails

- **Honesty.** Never call the top candidate "the activation event" before the experiment. Never present "one file in one folder on one device" or any figure as Dropbox's activation metric or rate; neither was published.
- **Privacy.** The export needs a pseudonymous user id, event names and timestamps only. Ask the user to strip emails, names and free-text fields before sharing. Do not join it to other personal data for this analysis.
- **Test participants.** Get consent before recording screen or voice, say what the recording is for and when it will be deleted, pay participants fairly for their time, and do not test on minors without a guardian's consent.
- **Rewards.** Do not require public posts, reviews or social shares to earn a reward: most platforms restrict incentivised posts, and endorsement rules in many countries require disclosure. Publish the reward terms, cap them, and keep rewards non-transferable and in the product's own unit. The 2010 Dropbox free-space tasks that paid 128 MB for a tweet or a Facebook post (reported by Lifehacker and CBS MoneyWatch) are not a model to copy today.
- **Experiments.** A push toward the action must not hide or break existing paths for the control group, and must not use deceptive design (pre-ticked consents, fake urgency).

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `product-currency-referral`: pay a two-sided referral in the product's own unit, triggered by the friend reaching the activation event found here, capped below the paid plan.
- `must-have-survey`: ask users who have used the core feature how they would feel if they could no longer use it, and compare the answer between activated and not-activated users.
- `free-plan-economics`: price what a free user costs and brings before giving away product units as rewards; a reward is a cost per activated user.
- `collaboration-loop`: if the activation event involves another person (sharing, inviting), model how each activated user brings in non-users.
- `signup-source-ledger`: activation rates differ by where sign-ups come from; split the definition's reach by source before judging a change.

## Sources

- Houston's account of the first usability tests, reproduced by Ben Brooks, 28 April 2011: https://brooksreview.net/2011/04/dropbox-folder
- Houston, "Startup Lessons Learned" deck, April 2010 (slides 12, 30): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Houston, "Startup Lessons Learned 2011" deck (slide 13): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-2011/9757230
- Sean Ellis on onboarding experiments by entry path, Intercom podcast, 7 June 2018: https://www.intercom.com/blog/podcasts/sean-ellis-growth/
- CBS MoneyWatch on the 250 MB Get Started reward, updated 9 August 2010: https://www.cbsnews.com/news/how-to-get-250mb-of-extra-dropbox-storage-free
- Dropbox blog, "The Official Dropbox Guide To Getting More Space!", 21 November 2011: https://blog.dropbox.com/topics/our-community/the-official-dropbox-guide-to-getting-more-space
- Engadget reproducing the Samsung press release, 30 August 2012: https://www.engadget.com/2012/08/30/50gb-free-dropbox-service-confirmed-for-samsung-galaxy-note-ii/
- Ivan Kirigin, "Growing a Monetized User Base", Growth Hacker Conference, November 2013: https://www.slideshare.net/slideshow/ivan-kirigin-growth-hacker-confernce-2013-standalone/28397162
- Dropbox blog, "The Great Dropbox Space Race!", 15 October 2012: https://blog.dropbox.com/topics/our-community/now-announcing-the-great-dropbox-space-race
- TechCrunch on the Space Race scoring, 15 October 2012: https://techcrunch.com/2012/10/15/dropbox-great-space-race
- Dropbox blog, "One giant leap for student-kind", 11 December 2012: https://blog.dropbox.com/topics/our-community/one-giant-leap-for-student-kind
- Dropbox blog, "Your photos, simplified (Part 1)", 23 February 2012: https://blog.dropbox.com/topics/product/your-photos-simplified-part-1
- Dropbox blog, "Your photos, simplified (Part III)", 21 June 2012: https://blog.dropbox.com/topics/product/your-photos-simplified-part-iii
- TNW on the Camera Upload beta cap, 3 February 2012: https://thenextweb.com/news/automatic-camera-uploads-come-to-new-dropbox-for-android-beta
- Jean-Denis Greze, "Growth, Engagement & Monetization @ Dropbox", undated (probably 2014): https://www.slideshare.net/slideshow/07-jean-denis-greze-dropbox-final/37744375
