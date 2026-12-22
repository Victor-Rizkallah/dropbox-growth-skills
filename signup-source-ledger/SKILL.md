---
name: signup-source-ledger
description: Build an honest account of where sign-ups come from, as Dropbox's 2010 slide did with 35% from referrals, 20% from sharing and the rest unlabelled. Maps raw sign-up sources into fixed categories, prints shares overall and by week with minimum-sample rules, never relabels unknown as word of mouth, estimates untracked word of mouth from a "how did you first hear about us" survey with an interval, checks whether a quoted growth rate matches start and end user counts, and audits claims for the classic mistakes (invites counted as sign-ups, a share of sign-ups read as incremental, cumulative growth credited to one programme). Adds Sean Ellis's early-adopter question as a monthly tracker. Use this whenever the user asks where users come from, attribution of sign-ups, channel mix, how much is word of mouth or organic or direct, whether a growth number or a case study adds up, month-over-month growth, "how did you hear about us" surveys, or mentions Dropbox's 3900% or 35% referral figures.
---

# Sign-up source ledger

Most teams cannot say where a third to a half of their sign-ups came from, and fill the gap with "word of mouth". This skill produces a ledger that keeps what is tracked apart from what is not, a survey estimate of how much of the unknown is word of mouth, a check on any quoted growth rate, and a claims audit that catches the mistakes made about Dropbox's own numbers.

## What Dropbox actually did

1. **April 2010, Houston's "Startup Lessons Learned" slide.** Registered users went from 100,000 in September 2008 to 4,000,000 in January 2010 ("15 mos later"), "mostly from word-of-mouth and viral". The slide gives 35% of daily sign-ups from the referral programme and 20% from "shared folders, other viral features", and "sustained 15-20%+ month-over-month growth since launch". It does not say whether the 35% is an average or a point in time.
2. **The rest was not labelled.** About 45% of daily sign-ups (our arithmetic) carry no label on the slide. Retellings call it word of mouth; the slide does not.
3. **Houston said it could not be measured.** In a 2011 Mixergy interview he said there was something in word of mouth that "we just can't measure".
4. **April 2011.** Fortune reported 30% of new sign-ups from referrals and 20% from file-sharing features, attributed to Houston. Same tracking, a year later.
5. **The tracked channels were mechanical.** Referral links and codes, and shared-folder invitations, carried their own tracking, which is why those two shares could be stated at all. The 20% was never split between shared folders, links and other features.
6. **Milestones.** One million users seven months after the September 2008 public launch (the 2010 deck); TechCrunch reported more than a million members on 24 April 2009, with Houston quoted at "around 22-25% growth month over month since launch".
7. **Sean Ellis's survey.** Ellis, Dropbox's first marketer, who by his own later accounts joined around the end of its beta in 2008 and stayed about six months (no primary source gives exact dates), said in 2024 that he repeatedly asked segmented lists of early users one question with two answers: like to be among the first to try new technology, or only try things useful to me. Over six months the answers flipped from 90% early adopter to mostly pragmatic. He gave no sample sizes or end figure. Whether he also asked "how did you hear about us" is not documented.
8. **2018.** The S-1 says users came through word-of-mouth referrals, in-product referrals and sharing, with a small share through paid marketing and pre-installs on hardware, and gives no percentages.

## What the legend gets wrong

- **"3900% growth from referrals."** 4,000,000 divided by 100,000 is 40 times, a 3,900% increase (our arithmetic). That is cumulative growth from every source over 15 months. The same slide credits referrals with 35% of daily sign-ups. "3900%" appears in no Dropbox source.
- **"2.8 million referrals."** The slide says 2.8 million direct referral invites were sent in the 30 days to April 2010. Invites, not sign-ups.
- **"60% growth."** The slide says the programme permanently increased sign-ups by 60%, with no baseline, period or control. It is a step in the sign-up rate, not a share and not cumulative growth.
- **"45% was word of mouth."** It was unlabelled, and Houston said word of mouth could not be measured.
- **"80% of users came from word of mouth."** That figure is LogMeIn's, from Sean Ellis, not Dropbox's.
- **"15 to 20% a month."** The start and end counts imply about 26% to 28% a month over 15 to 16 months (our arithmetic). The slide's "15-20%+" only holds as a floor. TechCrunch's 22% to 25% (April 2009) covers an earlier window.
- **"35%" and "30%" as one number.** Both are Houston's, a year apart.

## The mechanism

- **You can only count what carries a label.** Links, codes and share IDs label themselves. A friend who says "use Dropbox" over lunch leaves no trace; the new user types the address or searches for the name and arrives as direct or branded search.
- **The unknown share is where word of mouth hides, but not all of it is word of mouth.** It also holds broken tracking, privacy blockers, app installs that lost their referrer, and people who saw an ad days earlier. Only a survey can estimate the mix, and the survey has its own biases.
- **A share is not a cause.** 35% of sign-ups through referral links does not mean 35% of growth was created by the programme; some of those people would have joined anyway, and some would have come through another route.
- **Compound rates are easy to misquote.** A peak month is often reported as a sustained rate, and a growth multiple is often credited to whichever programme the speaker ran.

## Fit check

| Condition | If it fails |
|---|---|
| Sign-ups can be exported with a date and some source field (UTM, referrer, code, share ID, or blank) | Instrument first: carry a source on every sign-up. Until then, run only the survey and the growth check. |
| At least 100 sign-ups in the period, and 100 a week for weekly shares | Below that, report counts, not shares; pool weeks into months with `--period month`. The script prints "Too small to read" for any week or month under 100. |
| The user wants to know where users come from, not whether a channel caused them | If the question is "did the referral programme work", this ledger is the first step only. **Do not run this play as the answer to a causal question.** Use a holdout (the referral-loop-engineer skill in the companion Airbnb set, https://github.com/Victor-Rizkallah/airbnb-growth-skills, has a fuller design): randomly assign existing users to shown and not shown the programme; over a fixed period, count the new sign-ups attributed to each arm's users (referred sign-ups plus sign-ups from links they shared) per 1,000 users in the arm, and compare. Count sign-ups from any link an arm's users shared, not only referral-coded ones: the not-shown arm cannot produce referral-coded sign-ups at all, so a comparison on those alone is an upper bound on the lift (some of those people would have been told anyway). This measures the programme's effect on referral behaviour, not on total sign-ups. Size it before starting: with a baseline of b sign-ups brought per user over the period and a smallest lift worth detecting of d, each arm needs roughly 16 x b x (1 - b) / d^2 users when b is a share (at most one per user), and more when a few users bring many. Below that, the honest answer is that the effect cannot be measured yet. If links cannot be tied to arms, ask "how did you hear about us" of new sign-ups and randomise by region or week instead of by user. |

## What to get from the user

- A sign-up export with date, raw source and sign-up ID, for at least the last 8 weeks (12 is better), and the meaning of each raw source label.
- Any survey answers to "how did you first hear about us", with how many new users were asked.
- For a growth claim: the quoted rate and its wording ("or more", "sustained", "average"), the start and end user counts with dates, or a dated series.
- Any claims to audit: decks, case studies, investor updates.

Ask once, in one message. If the user cannot supply something, state the assumption you make in its place, mark it in the output, and carry on. Never stall. If a raw source label is ambiguous, ask once; if there is no answer, map it to direct_or_unknown and say so, never to a guessed channel.

## Procedure

1. **Map the sources.** Write a map from every raw source label to one of the fixed categories, in the format of `assets/example_source_map.csv`:

   | Category | Put here |
   |---|---|
   | referral_code | Referral links and codes from a referral programme |
   | in_product_share | Sign-ups that arrived through a shared object (file, folder, board, link) |
   | paid | Paid search, paid social, display, affiliates paid per sign-up |
   | press_or_launch_code | Press, launch platforms, newsletters, event or venue codes |
   | organic_search | Unpaid search, including branded search, and AI assistant referrers (chatgpt.com, perplexity.ai) |
   | partner | Marketplaces, integrations, pre-installs, resellers |
   | direct_or_unknown | Blank, direct, "(none)", and anything you cannot place |

   Branded organic search is partly word of mouth in disguise; keep it in organic_search and say so in the write-up rather than moving it. AI assistant referrers are unpaid discovery the user asked for, so they go in organic_search too; give each domain its own map row so they can be counted apart later.

   A raw_source ending in `*` is a prefix row: `ref_*` covers every per-user code such as `ref_abc123`. An exact row beats a prefix, and the longest matching prefix wins.

2. **Run the ledger.**

   ```
   python scripts/source_ledger.py ledger assets/example_signups.csv --map assets/example_source_map.csv
   ```

   - The sign-ups file needs `date` (YYYY-MM-DD; a time after the date is ignored, and no time zone is converted) and `source`; `signup_id` is optional and checked for duplicates. A blank source counts as direct_or_unknown. The file must be UTF-8.
   - `--map` is the label map. A label in neither the map nor the category list stops the script; every such label is listed, one per line.
   - `--period month` reads calendar months instead of weeks (Monday start). A week or month with fewer than 100 sign-ups prints "Too small to read".
   - Shares overall come with 95% Wilson intervals. With at least 8 full readable weeks (or 4 full months), the first four weeks (two months) are compared with the last four (two), in share and in mean sign-ups per week (month). A change in share is reported only at p below 0.05 divided by the 7 categories. For each changed share the script says whether the category's own count moved; a share that fell while the count stayed about level (within 10%, or not distinguishable) fell because other sources grew. It warns of relabelling only when a tracked category rose while direct_or_unknown fell in count by a similar amount and the total did not rise.

   For the example the script prints 2,821 sign-ups from 7 September to 29 November 2026: referral_code 11.4%, in_product_share 14.1%, paid 9.0%, press_or_launch_code 5.5%, organic_search 17.9%, partner 3.2%, direct_or_unknown 38.9%; tracked person-to-person 25.6%. It reports that referral_code rose by 10.1 points (6.3% to 16.4%, p < 0.001; 15.2 to 39.8 sign-ups a week) and press_or_launch_code fell by 4.9 points (22.2 to 10.5 a week; a launch spike in the second week), and that direct_or_unknown fell 4.2 points without reaching significance. No relabelling warning: unknown's weekly count (98.0 to 88.8) did not fall by more than chance. The example was generated with the referral share stepping from 6% to 16% in week 7 and a press spike in week 2; a file with no change reports none. With `--period month` the example has one full month, so the change check says it is too small to read.

3. **Run the survey, if there are answers.** Use `references/survey-kit.md` for the question, the answer codes and how to code free text.

   ```
   python scripts/source_ledger.py survey assets/example_survey.csv --ledger assets/example_signups.csv --map assets/example_source_map.csv --asked 1650
   ```

   - The survey file has `answer` and `count`; answers must be one of the codes in the kit. "dont_remember" is left out of the shares.
   - `--ledger` and `--map` compute the tracked person-to-person share (referral_code plus in_product_share) for comparison; or pass `--tracked-share 0.26`. Rates are fractions or percentages with the sign; a bare 26 is refused.
   - `--asked` is the number of new users shown the question; the script warns below a 20% response rate.

   Verdicts, from a fixed list: too small to read (under 100 usable answers); untracked word of mouth present (the low end of the survey's person-to-person interval is above the tracked share); survey and ledger agree (the interval includes the tracked share); survey finds less than tracking; no tracked share given. For the example: 53.5% person-to-person (48.6% to 58.4%) against 25.6% tracked, a gap of 28.0 points (23.1 to 32.8), "untracked word of mouth present". On the point estimate the gap is about 72% of the unknown share: an upper bound on how much of unknown is word of mouth, reached only if none of it hides in branded search.

4. **Check any growth claim.**

   ```
   python scripts/source_ledger.py growth --start-users 100000 --end-users 4000000 --months 15-16 --quoted-rate 15%-20% --quote-is-floor
   python scripts/source_ledger.py growth --counts assets/example_user_counts.csv --quoted-rate 20%
   ```

   - `--months` takes a number or a range when the period is uncertain. `--counts` takes dated cumulative users instead; monthly counts are treated as calendar months, other spacing is scaled to 30.4 days.
   - `--quoted-rate` takes one rate or a range; `--quote-is-floor` when the claim says "or more".
   - A quote within half a percentage point of the arithmetic is treated as matching, since quotes are rounded.
   - Check the ledger's total sign-ups over a period against the change in user counts used here for the same period; if they disagree by a wide margin, say so before reading either.

   Verdicts: quote matches the arithmetic; consistent only as a floor; quote is below the arithmetic; quote is above the arithmetic; too small to read (one dated count). The Dropbox line prints 25.9% to 27.9% and "consistent only as a floor". The example series prints 18.0% a month, lowest interval 12.0%, highest 25.0%, and "quote is above the arithmetic", with 4 of 11 months at or above 20% (the early ones).

5. **Audit the claims.** For every number the user quotes or plans to publish, check it against this table and rewrite it if it fails:

   | Mistake | Test | Fix |
   |---|---|---|
   | Invites counted as sign-ups | Is the count of messages sent, or of accounts created? | Report invites, sign-ups and activations as three numbers |
   | A share of sign-ups read as incremental | Does the sentence say the channel "drove" or "added" users? | Say "came through"; incrementality needs a holdout |
   | Cumulative growth credited to one programme | Is a multiple of users (40x, 3900%) next to a programme's name? | State the programme's share of sign-ups over the same period, and that the rest came from elsewhere |
   | Unknown relabelled as word of mouth | Does "word of mouth" include direct or unknown? | Report unknown as unknown; quote the survey estimate separately with its interval |
   | A peak rate quoted as sustained | Does the quoted monthly rate exceed the compound rate from start and end counts? | Quote the compound rate, or the range of monthly rates |
   | A number without a denominator | "Cost per acquisition", "conversion", "rate" with no "of what" | Name the denominator (sign-up, trial, paying customer) |
   | Another company's figure borrowed | Is the source someone else's product (LogMeIn's 80%)? | Remove it or attribute it correctly |

6. **Set up the monthly tracker.** Add Ellis's early-adopter question to the survey (the kit has the wording and reading rule), and rerun the ledger and survey monthly. The crossover from mostly early adopters to mostly pragmatists is the signal to change positioning from new technology to usefulness.

## Output template

```
# Sign-up sources: <product>, <period>

## Summary
<tracked share, unknown share, survey estimate of untracked word of mouth with interval, any significant change, growth-claim verdict>

## Source map
| Raw source | Category | Note |

## Ledger
<script output: overall table, weekly table, change check>

## Survey estimate
<script output and verdict; response rate; caveats>

## Growth check
<script output and verdict for each claim>

## Claims audit
| Claim as written | Mistake | Rewritten |

## Monthly tracker
<question wording, cohort, reading rule, next three run dates>

## Assumptions
<every assumed input or mapping, marked>
```

## Guardrails

- **Never relabel direct_or_unknown as word of mouth,** in the ledger, a chart or a sentence. Quote the survey estimate beside it, with its interval and response rate.
- **Survey consent and privacy.** Ask the question in the product after sign-up, keep it optional, and store answers without free text that identifies third parties (people sometimes name the friend). Do not link answers to marketing profiles without consent.
- **Do not publish a share as a cause.** "35% came through referrals" is a ledger fact; "referrals drove 35% of growth" is a causal claim the ledger cannot support.
- **Label your own arithmetic.** When a figure is computed rather than reported (a compound rate, a remainder), say so, as this skill does for Dropbox's 45% and 26% to 28%.

## Related skills

These belong to the same set. If one is not installed, use the one-line version here and carry on.

- `product-currency-referral`: a two-sided referral paid in the product's own unit, sized against the free and paid plans, capped, and paid on install or first use.
- `collaboration-loop`: model growth from users sharing work with non-users, and keep share sign-ups apart from referral sign-ups.
- `community-launch-bundle`: one launch day across several communities with a code per venue, so launch sign-ups land in press_or_launch_code, not unknown.
- `demand-harvest-check`: before spending on paid search, check whether there is demand to harvest and whether the channel can pay back.
- `must-have-survey`: ask how users would feel if they could no longer use the product and read it with intervals and segments.

## Sources

- Drew Houston, "Startup Lessons Learned" deck, April 2010 (100,000 to 4,000,000; 35%, 20%; 15-20%+; 2.8 million invites; 60%; one million at seven months): https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Andrew Warner, Mixergy interview with Drew Houston, 21 December 2011: https://mixergy.com/interviews/drew-houston-dropbox-interview/
- JP Mangalindan, Fortune, "Dropbox: 25 million users and counting", 18 April 2011: https://fortune.com/2011/04/18/dropbox-25-million-users-and-counting/
- Jason Kincaid, TechCrunch, "Dropbox: Now Effortlessly Syncing Files For 1 Million Members", 24 April 2009: https://techcrunch.com/2009/04/24/dropbox-now-effortlessly-syncing-files-for-1-million-members/
- Lenny's Podcast with Sean Ellis, 5 September 2024 (the early-adopter question; LogMeIn's 80%): https://www.lennysnewsletter.com/p/the-original-growth-hacker-sean-ellis
- Intercom podcast with Sean Ellis, 7 June 2018 (his role at Dropbox): https://www.intercom.com/blog/podcasts/sean-ellis-growth/
- Dropbox Form S-1, 23 February 2018: https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
