---
name: must-have-survey
description: Run and read the "how would you feel if you could no longer use this product?" survey that Sean Ellis wrote at Xobni and ran at Dropbox, without fooling yourself. Checks the survey design before it goes out (who is asked, who is left out, wording, follow-ups), then reads the answers with a script that gives the share "very disappointed" with an interval, says in plain words where it sits against the 40% rule of thumb, how many responses would settle it, which segments are clearly above, what the very disappointed value and would use instead, and warns when lock-in rather than value drives the score. Ends in a positioning statement written from those users' own words. Use this whenever the user mentions product-market fit, PMF, the Sean Ellis test, the 40% test, a "very disappointed" score, a must-have or disappointment survey, asks whether they have product-market fit, who their real users are, or shares survey responses and asks what they mean.
---

# Must-have survey

The question "How would you feel if you could no longer use this product?" sorts users by how much they would lose. Its value is in who answers "very disappointed" and why, more than in the score. This skill checks the survey before it is sent, reads the answers with intervals and by segment, and turns the very-disappointed group's own words into a positioning statement.

## What Dropbox actually did

1. **The question came from Xobni, not Dropbox.** Sean Ellis said in August 2024 that he first wrote it during an interim role at Xobni, between LogMeIn and Dropbox. He used it to find the users who would be very disappointed and study them, not as a benchmark.
2. **He was Dropbox's first marketing hire.** Ellis said in 2018 that he joined when the company was fewer than 10 people, all engineers, and that building a culture of growth and experimentation was in his contract. In 2024 he put his start "about six months after" leaving LogMeIn; no primary source gives exact dates.
3. **Surveys were part of the job.** Drew Houston's April 2010 deck credits Ellis with "surveys, split tests, landing page/signup flow optimizations, encourage sharing" (slide 30). Ellis said in 2018 that he wanted to understand growth from data and from qualitative surveys, so as not to break it.
4. **The Dropbox result, as he recalls it.** In 2024 Ellis said 50% of people said they would be very disappointed without the product. He gave no sample size, date, or definition of who was asked. It is a recollection, about 16 years later, of a survey from about 2008.
5. **The 40% line came later, from experience.** Ellis said he came to think the line is "probably around 40%", from seeing that companies with high shares succeeded more often.
6. **Dropbox already had strong word of mouth.** Ellis said Dropbox had it before referral rewards existed; the job was to add growth tactics without breaking what worked.

## What the legend gets wrong

- **"Dropbox used the Sean Ellis test to find product-market fit."** Ellis ran the question there and recalls 50%. No source records any product or messaging change at Dropbox that followed from it.
- **The repositioning story is Lookout's.** Ellis's detailed account of a survey leading to repositioning, with the share rising from 7% to 40% in two weeks and to 60% six months later, is about Lookout, not Dropbox.
- **40% is a rule of thumb, not a benchmark.** It is one practitioner's judgement from the companies he saw. The often-repeated "nearly 100 startups" behind it was not found in his own words. Nobody has published a validation of the line.
- **"Ellis ran growth at Dropbox for years."** In his own words he was the first marketing hire; secondary sources describe an interim role of roughly 2008 to 2009, which no primary source confirms.
- **"80% of new users through word of mouth"** is Ellis's figure for LogMeIn, not Dropbox.

## The mechanism

- **It sorts users by loss, which exposes the segment and the benefit that matter.** The very-disappointed group tells you who the product is already essential for and in what words they describe its value. That is the input for positioning, for targeting acquisition at more people like them, and for deciding what not to break.
- **The score is only meaningful among people who have had the value.** Someone who signed up and never got past setup cannot judge. Someone who left is not asked at all, which flatters the score.
- **Lock-in imitates love.** Users who have sunk effort in, or whose data is stuck, say "very disappointed" for reasons that are not value. Ellis gives a website builder that scored about 90% this way.
- **A difference of a few points is noise at normal survey sizes.** Around 40%, 100 responses give an interval of about plus or minus 10 points (our arithmetic); telling a true 50% from the 40% line with an 80% chance needs about 190 responses (our arithmetic).

## Fit check

| Condition | If not |
|---|---|
| Users exist who have used the core feature enough to judge it (about 100 or more you can ask) | **Do not run this play.** Get people to the core action first with `activation-event-finder` (fallback: watch five new users try the first run and fix where they stop), or interview the few you have. |
| The respondents choose to use the product themselves | If use is mandated (an employer-chosen tool), the answer measures the buyer's choice, not the user's need. Interview users and buyers separately instead. |
| The question you need answered is "who is this essential for and why" | If it is "which of two versions is better", run an experiment; this survey cannot compare versions. |
| You can expect at least 40 usable responses, 30 per segment you want to read | The script will say "too small to read". Survey a wider group of qualified users or wait. If a number is wanted now (say 22 beta users and an investor deck), offer a retention curve of those users and interview findings quoted with counts ("9 of 22 said they would go back to a paper diary") instead of a share. |
| The result will be read with its interval | If the plan is to quote one number to investors, stop: the read-out is the interval and the segment, not the headline. |

## What to get from the user

- The product, its core feature, and what "used enough to judge" means in events (for example: did the core action on at least three different days in the last 30).
- Who they plan to survey, through which channel, and how many people that is.
- The exact wording they plan to use, including any introduction and the order of questions.
- Which follow-up questions they plan, and whether free text will be coded.
- The segments that matter: plan, role, company size, use case, acquisition source.
- Whether churned users will be asked anything.
- If the survey has run: the responses file with the answer column, segment columns, a usage measure, and coded or raw follow-up answers.

Ask for all of this once, in one message. If the user cannot supply something, state the assumption you are making (for example "used enough to judge = core action in at least 2 of the last 4 weeks"), mark it in the output under Assumptions, and carry on. Never stall waiting for data you can work around.

## Procedure

1. **Check the design before anything is sent.** Report each line as pass, fix, or missing.

   | Check | Rule |
   |---|---|
   | Who is asked | Only users past the usage bar: they have used the core feature enough to judge. Exclude staff, friends, investors and anyone paid to try the product. |
   | Who is left out, and said so | Churned users and never-activated users are not in the share. Say this next to the result. If churn is high, send churned users a separate short survey (why did you stop, what do you use now) and report it beside the main one. |
   | The question, first | "How would you feel if you could no longer use <product>?" asked before any other question, with no preamble that praises the product or hints at the answer. |
   | The answers | Exactly four: Very disappointed; Somewhat disappointed; Not disappointed (it isn't really that useful); N/A, I no longer use <product>. Same wording every time, so surveys can be compared. |
   | Follow-ups that make it usable | What is the main benefit you get from <product>? What type of person would benefit most from it? What would you use instead if it were gone? What would that alternative fail to do for you? All open text, coded afterwards. Without the last one, the "unlike X, which ..." clause of the positioning statement is an assumption. |
   | Segments | Captured from product data, not asked: plan, role, company size, use case, acquisition source, usage. |
   | Size | At least 40 usable responses to read anything, 30 per segment; about 400 to read the overall share to within plus or minus 5 points. |
   | Response rate | Record how many people it was sent to (`--asked`). Below about 20%, respondents are probably keener than the rest and the share is likely an overestimate; say so beside it. |
   | Incentives | If any, the same for everyone and not conditional on the answer. |

   **If the survey has already run with a flawed design** (a leading question first, a 1 to 4 scale with no "I no longer use it" option, sent to the whole email list), still read it, but: list each flaw and the direction it biases the share (a leading question or intro and a low response rate push it up; sending to the whole list and having no "no longer use it" option push it down, because never-activated and former users land in the count); when the biases all push one way, treat the share as an upper (or lower) bound, and when they pull both ways, say the direction is unknown; do not quote the number outside the team; and say what to re-run, with the fixed design, before deciding anything.

2. **Code the free text.** Read 50 benefit answers and write a codebook of five to eight codes in the users' language (`fewer_no_shows`, not `efficiency`). Always include `switching_cost` and `sunk_effort` for answers about the pain of moving or the effort already spent. Two people code the same 30 answers, compare, and refine the codebook before coding the rest. If you are coding alone (an assistant with no second coder), code everything once, then re-code a random 30 blind after a break or in a fresh pass without looking at the first codes, or ask the user to code those 30; report the share on which the two codings agree, and refine the codebook if it is under 9 in 10. Code "who is it for" and "alternative" the same way. Never create a code to fit the answer you hoped for.

3. **Run the read-out.**

   ```
   python scripts/survey_readout.py assets/example_responses.csv --id-col respondent_id --segment practice_type,plan --usage-col bookings_30d --min-usage 5 --benefit-col main_benefit --who-col who_for --alt-col alternative --text-col why_text
   ```

   - `responses` (positional): one row per respondent. Only the answer column is required (`--answer-col`, default `answer`).
   - Recognised answers: the four above, ignoring case and spacing; "Not disappointed" may carry a bracketed note; anything starting "N/A" or "I no longer use" counts as N/A. Any other label (a 1 to 4 scale, a translation) stops the script with the labels listed. Say what each means with `--map "4=very"`, repeated; meanings are very, somewhat, not, na. A label given two meanings is refused. The script never guesses, and neither should you: for a numeric scale, find out from the survey tool or the user which end is "very disappointed", map only that top box to very, and state the mapping under Assumptions.
   - `--asked`: how many people the survey was sent to; prints the response rate and warns below 20%.
   - N/A answers are left out of the share; the sensitivity table shows them counted.
   - `--id-col`: duplicate respondents are refused.
   - `--segment`: comma-separated columns to break down by.
   - `--usage-col` and `--min-usage`: leave out respondents below the usage bar (they could not judge). Without `--min-usage`, usage is used only for the usage bands.
   - `--benefit-col`, `--who-col`, `--alt-col`: coded follow-ups, tabulated among the very disappointed.
   - `--text-col`: free text; prints up to `--quotes` (default 8) verbatim answers from the very disappointed, most common benefit first.
   - `--lockin-codes` (default `switching_cost,sunk_effort`): benefit codes treated as lock-in.
   - `--line` (default 0.40, or "40%"; a bare 40 is refused): the comparison line.
   - `--min-segment` (default 30): responses needed to read a segment.

   `assets/example_responses.csv` is an invented appointment-booking app for independent clinics. 520 rows: 5 blank, 25 N/A, 40 below the usage bar of 5 bookings in 30 days, 450 counted. Physiotherapy practices are clearly above 40%; the overall figure is not. The script should print:

   - Overall: 152 of 450 = 33.8%, 95% interval 29.6% to 38.3%, **clearly below 40%**.
   - practice_type = physio: 75 of 130 = 57.7%, simultaneous interval 46.2% to 68.4%, **clearly above 40%**. Dental 23.6% and salon 20.0% clearly below; counselling 30.0% cannot tell; paid 37.0% cannot tell; free 29.9% clearly below.
   - Among physio's very disappointed: `fewer_no_shows` 66.7%, who-for `solo_physio` 57.3%, top alternative `paper_diary` 42.7%, and their own quotes listed first. Across all very disappointed, the alternative most named is `competitor_app` (38.8%).
   - Lock-in check: 9.9% of very-disappointed reasons, below the 25% warning line. With the 15 lock-in answers set aside the overall share is 30.4% (26.4% to 34.8%) and physio 56.9% (45.4% to 67.7%); neither verdict changes.
   - Sensitivity: the verdict changes only if the line moves to 35%.

4. **Read the verdicts.** Every share gets one of four verdicts:

   | Verdict | Meaning |
   |---|---|
   | clearly above 40% | The whole interval is above the line |
   | clearly below 40% | The whole interval is below the line |
   | cannot tell from 40% | The interval includes the line; the line printed below it says how many responses would settle it |
   | too small to read | Under 40 responses overall or under `--min-segment` in a segment |

   Overall intervals are 95% Wilson intervals. Segment intervals are simultaneous 95% across every segment read (Bonferroni), so with several segments one clearing the line by chance stays unlikely; this is why a segment at 45% of 40 responses will usually read "cannot tell". Usage bands use the same correction across three bands. If the share rises steeply with usage, the script says so: part of what the survey measures is how much people use the product.

   **Lock-in.** Whenever benefits are coded, the script prints the share with lock-in answers set aside, with its interval and verdict, overall and for every segment above the line (with the segment's simultaneous interval), and says when that changes a verdict. Set aside means those respondents stay in the count of responses and stop counting as very disappointed. When lock-in codes make up 25% or more of the very-disappointed reasons, or are the single most common reason, it also warns. Report the set-aside share as the one to judge when there is a warning or when it changes a verdict, even below the 25% line.

5. **Write the positioning statement from their words.** Use the segment that is clearly above the line if there is one (the script prints its benefits, who-for answers, alternative and quotes separately); otherwise the whole very-disappointed group. A segment counts only if it is still clearly above the line with lock-in answers set aside: the script says "Do not position from" a segment whose place rests on lock-in, and warns when lock-in is a quarter or more of a segment's very-disappointed answers.

   "For <who: the top 'who is it for' answer, in their words> who <the problem, from their quotes>, <product> <the top benefit, in their words>, unlike <the top alternative>, which <what the alternative fails at, from their quotes>."

   Every phrase must trace to a code or a quote in the output; mark any phrase that does not as an assumption. For the example: "For physiotherapists running their own practice who lose income to missed appointments, Pinmoor sends the reminders that get clients through the door, unlike a paper diary, which cannot chase anyone." The example survey did not ask what the alternative fails at, so "which cannot chase anyone" is inferred from quotes about reminders and must be marked as an assumption. Note that the alternative for this segment (a paper diary) differs from the overall answer (a competitor app): positioning for the must-have segment is not positioning for everyone.

6. **Decide what to do with it.**
   - A segment clearly above the line: aim acquisition and onboarding at more people like them, protect the benefit they name, and do not dilute it for segments that score low.
   - Overall cannot tell, no segment above: survey more qualified users before drawing a conclusion; the script gives the number.
   - Clearly below everywhere: read the somewhat-disappointed group's benefits and alternatives; the product may solve a real problem for nobody in particular yet.
   - Lock-in warning: treat the score as unproven; ask what users would need to stay if moving were free.

7. **Check the stated feeling against behaviour.** Join responses to retention: do the very disappointed actually stay longer? If `activation-event-finder` has been run, compare the share among activated and not-activated users. Re-run the survey with the same wording and audience rule after major changes, and compare intervals, not points.

## Output template

```
# Must-have survey: <product>

## Verdict
Overall share with interval and verdict; any segment clearly above the line.

## Design check
Table of checks: pass / fix / missing, with the fix.

## Who answered
Rows, blanks, N/A, below the usage bar, counted. Who was not asked (churned, never activated).

## Overall
Share, interval, plain-words position, responses needed.

## Segments and usage
Script tables. Which segment to look at and why.

## Why the very disappointed use it
Benefits, who it is for, alternatives (overall and for the segment above the line). Lock-in check.

## Their words
Quotes used, checked for personal details.

## Positioning statement
The statement, each phrase traced to a code or quote.

## Next steps
What to change, whom to target, when to re-survey.
How the next survey will be judged: same wording and audience; success = the target segment's interval stays above the line and the overall interval moves up; failure = the lock-in share rises or the segment's interval falls to include the line.

## Assumptions
Every input assumed for lack of data, so the user can correct it.
```

## Guardrails

- **Honesty.** Do not present a share above 40% as proof of product-market fit, or below it as proof of none. Do not cite Dropbox's 50% as a benchmark: it is an unsourced recollection with no sample. Do not say Dropbox used the survey to change its product or positioning.
- **Respondents' data.** Tell respondents what the answers are for. Keep free text away from names, emails and account details when sharing; strip any personal details that appear in quotes. Follow the consent rules for email and in-product messages in the countries you send to.
- **Incentives.** Never reward a particular answer or hint at the answer wanted. If you offer an incentive, offer the same to everyone who responds.
- **No cherry-picking.** Report every segment read, including the ones below the line. A segment chosen after seeing the data is a lead to test with the next survey, not a finding.
- **Do not survey minors** without a guardian's consent.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `activation-event-finder`: define "used enough to judge" from the early action that predicts retention, and compare survey answers between activated and not-activated users.
- `signup-source-ledger`: add acquisition source as a segment; the must-have segment often arrives through one channel.
- `product-currency-referral`: ask the very disappointed to refer others at the moment they get value, paid in the product's own unit.
- `free-plan-economics`: when free and paid users answer differently, check what each costs and brings before changing the free plan.
- `team-cluster-finder`: if the segment above the line is people at the same companies, those companies are candidates for team plans.
- `community-launch-bundle`: use the positioning statement as the core of a launch message aimed at the must-have segment.

## Sources

- Sean Ellis on the question's origin at Xobni, the Dropbox 50%, the 40% line, Lookout, and word of mouth, A Product Market Fit Show, 15 August 2024: https://pmfshow.buzzsprout.com/1889238/episodes/15580805
- Sean Ellis on joining Dropbox as first marketing hire and on survey-driven growth, Intercom podcast, 7 June 2018: https://www.intercom.com/blog/podcasts/sean-ellis-growth/
- Drew Houston, "Startup Lessons Learned" deck, April 2010 (slide 30): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
