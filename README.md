# Dropbox growth skills

Ten of Dropbox's early growth plays (2007 to 2012), rebuilt as skills an AI assistant can run on your product today. Each one is checked against primary sources, says what the popular version of the story gets wrong, and ends in a concrete deliverable.

A skill is a folder containing a `SKILL.md` (instructions the AI loads when the task matches), plus reference files and scripts it uses while working.

These suit products people adopt on their own: software, apps and tools with self-serve sign-up. For two-sided marketplaces, see the companion set: [Airbnb growth skills](https://github.com/Victor-Rizkallah/airbnb-growth-skills).

## The skills

| Skill | Use it when | What the AI produces | Bundled tool |
|---|---|---|---|
| `dropbox-growth-playbook` | You have an open growth question | A diagnosis and the one play to run | |
| `community-launch-bundle` | Planning a launch across communities and press | Community map with each venue's rules, demo brief, timed launch-day schedule, one capped code per venue, capacity plan, a read-out that credits no venue without its own code | Launch worksheet |
| `gated-beta-release` | You have a waiting list or a limit on how many new users you can take | Week-by-week batch plan sized to capacity, drops and codes, what early users keep, conditions for opening fully, a read of which codes sent users who stayed | `release_plan.py` |
| `demand-harvest-check` | Before spending on search ads or any paid channel | Whether anyone is searching for the solution, cost per paying customer with the denominator named, payback, break-even cost per click, a test design | `paid_viability.py` |
| `must-have-survey` | Asking whether users would miss the product, and who | Design check before sending, the "very disappointed" share with an interval, segments clearly above the line, a lock-in warning, a positioning statement in users' own words | `survey_readout.py` |
| `activation-event-finder` | New users sign up and go quiet | The early action that predicts staying (and the lookalikes that do not), a five-person first-run test, the experiment that tests cause, reward rules tied to the action | `activation_finder.py` |
| `signup-source-ledger` | Nobody can say where sign-ups come from | Shares by fixed source category with "unknown" kept as unknown, a survey estimate of untracked word of mouth, a check on any quoted growth rate, a claims audit | `source_ledger.py` |
| `collaboration-loop` | Users send work to people who are not users yet | New users per existing user per period with a range, what each rate would need to reach for the loop to compound, account-wall options, a notification inventory, an attribution plan | `loop_model.py` |
| `product-currency-referral` | Adding or fixing a referral reward | Candidate reward units scored against the free and paid plans, the reward and cap, the qualifying action, where the ask goes, abuse controls | `reward_sizing.py` |
| `free-plan-economics` | Deciding whether to launch, keep or change a free plan | What a free user costs and returns, break-even conversion, where to set the limit, a dormant-account policy, whether a partner bonus deal pays | `free_plan_model.py` |
| `team-cluster-finder` | Individuals at the same companies already use the product | Organisations ranked by a stated rule, revenue from moving them to a team plan, the offer, an in-product prompt and its trigger, a first outreach message | `team_clusters.py` |

## Install

**Claude (desktop or web).** In `dist/` there is one `.skill` file per skill. Upload them where you manage skills in Claude's settings.

**Claude Code.** Copy the skill folders into `~/.claude/skills/` (available everywhere) or into `.claude/skills/` inside a project.

**Other agents.** Any agent that supports the open Agent Skills format (a folder with a `SKILL.md`) can load these folders as they are. Check your tool's documentation for where skills live.

**Any chat assistant.** Paste the contents of a `SKILL.md` into the conversation or into a project's instructions, and attach the files from that skill's `references/`, `scripts/` and `assets/` folders. Then describe your problem.

The scripts need Python 3.8 or later and nothing else. Run any of them with `--help`. Each skill's `assets/` folder has example input files showing the expected format.

## Try it

After installing, say something like:

- "Growth is flat and I don't know what to work on next."
- "We have 6,000 people on a waiting list. How should we let them in?"
- "Here's our event export. What should our activation metric be?"
- "We're about to put money into Google Ads. Good idea?"
- "Our free plan costs a lot and few people upgrade. Keep it?"
- "What should we give people for referring a friend?"

## What is different about these

- **Sourced.** Every "what Dropbox did" section comes from the founder's own slides and posts, the company blog, interviews with the people who did the work, or the 2018 public filing, with links at the bottom of each skill.
- **Honest about the legend.** The waiting list did jump from about 5,000 to 75,000 in a day, but on a day with two press posts and three community posts, so the video cannot take the credit alone. "3900% growth from referrals" is total user growth from every source; Dropbox's own slide put referrals at 35% of daily sign-ups. The much-quoted activation metric, one file in one folder on one device, has no traceable source. Each skill says what is known, what is one person's recollection, and what nobody published.
- **No borrowed benchmarks.** A Dropbox figure is one company's number with a date. The skills use your numbers and label Dropbox's as history.
- **They compute.** Nine scripts do the arithmetic that usually gets skipped: batch sizes from capacity, cost per paying customer and payback, survey shares with intervals, which early action still predicts retention among equally active users, source shares week by week, a sharing loop's rate with a range, whether a reward is too small to notice or large enough to replace the paid plan, what a free user costs, and which organisations already have a cluster of users.
- **They say no.** The scripts are built to refuse a conclusion the data does not support: "too small to read" below a stated sample, no activation event named from noise, no survey segment called a winner by chance, no venue credited without its own code.
- **Careful with people's data.** The team skill works from email domains, never addresses, and will not tell an employer which of its staff use a product.

## How they were tested

Each skill was handed to an independent AI agent with a realistic request from a company unlike Dropbox: an open-source developer tool, a children's reading-tutor service, invoicing software for freelancers, a meeting-transcription product, a fitness-class booking app, a design-proofing tool, a family meal planner, a meditation app, a consumer budgeting app and a will-writing service, among others. The agent followed the skill, generated its own data with a known answer planted in it, checked the scripts' numbers by hand, tried bad inputs, and reported where the skill was vague, wrong or stuck. Requests where the right answer is "do not run this play" were included on purpose.

The first round found no wrong arithmetic and about forty real problems, mostly verdicts worded too confidently at the edges: a batch plan that could overbook a scarce resource, a "cannot tell yet" given when both ends of the range paid back, a team-plan verdict given to a consumer app with one family on a shared domain. Those were fixed and a second round of fresh agents tested the fixed versions. It confirmed the fixes and found about thirty smaller issues plus one modelling flaw: dormant free accounts were being costed at what active users hold today, not at what they held when they went quiet, which overstated the cost of a free plan. Those were fixed too. The second-round fixes were checked by rerunning every example and the input tests below, not by a third round of agents.

Separately, every script was run against 1,311 malformed inputs (empty files, missing columns, text in number fields, negatives, wrong separators, files exported from spreadsheets, bad flags) and against 72 datasets with no real effect in them, to check that it refuses bad input in one plain sentence and does not find effects in noise.

That is a test of whether an AI can follow the skills and whether the arithmetic is right. It is not evidence that the plays will work for your product. That is what the pilots and tests inside each skill are for.

## Limits

- The history is as accurate as public sources allow. Where sources conflict or a claim rests on one person's recollection, the skill says so.
- Nothing here is legal or financial advice. Referral messages, invitations, outreach to users, account closures and use of other platforms all have rules that vary by country and platform. The skills flag where to check.
- Community rules and ad platform policies change. The skills tell the AI to confirm them against current pages before anything is posted or bought.
- The scripts handle the specific analyses described. They are planning and reading aids, not a replacement for an analytics platform or an analyst.

## Licence

Free to use, adapt and share. No affiliation with or endorsement by Dropbox.
