---
name: dropbox-growth-playbook
description: Diagnose where a self-serve or freemium product's growth is stuck and choose the right play from the Dropbox early-growth skill set (community-launch-bundle, gated-beta-release, demand-harvest-check, must-have-survey, activation-event-finder, signup-source-ledger, collaboration-loop, product-currency-referral, free-plan-economics, team-cluster-finder). Use this first whenever the user asks an open growth question such as "how do we grow", "growth is flat", "what should we work on next", "how did Dropbox grow", "what would Dropbox do", "should we do freemium, referrals or ads", or describes a growth problem for a SaaS, app or product-led business and it is not yet obvious which single skill applies.
---

# Dropbox growth playbook: pick the play

Ten plays, each rebuilt from what Dropbox did between 2007 and 2012 and checked against primary sources: the founder's own slides and posts, the company blog, and the 2018 public filing. This skill chooses one. Dropbox ran them roughly in sequence, each when its precondition was met, and the common mistake is to start with the famous one (the referral programme) before the things it depended on are in place.

## Two checks before diagnosing

- **Is it a history question?** If the user asks how Dropbox grew and has no product of their own in view, answer from the sequence table below, say which parts of the popular story do not hold (each skill's "What the legend gets wrong" has them), and skip the diagnosis.
- **Is it a marketplace?** These plays suit products one person can adopt alone: software, apps and tools with self-serve sign-up. If the problem is getting buyers and sellers in the same place at once, say so and point to the companion Airbnb set: https://github.com/Victor-Rizkallah/airbnb-growth-skills

## Diagnose first

Get answers to these, from the user or from their data. Ask only what you cannot infer, and at most once. If the answers are not available, choose on what you have, say which assumption the choice rests on, and name the answer that would change it.

1. Is there a working product, and how many people use it each week? Is that number growing?
2. Where is the biggest drop: people hearing about it, signing up, getting value the first time, coming back, paying, or spreading it?
3. What did the user ask for: more users, users who stay, more revenue, or a decision on something specific (a free plan, a referral reward, an ad budget)?
4. Do users recommend it without being asked? Is there evidence, or is it a hope?
5. Does normal use involve sending work to someone else, and does the free plan limit something users run into?
6. Do several people at the same organisation already use it on their own?
7. What can the team do this month: write code, talk to users, spend money?

## Choose

Match on the drop (question 2) and on what the user asked for (question 3).

| Where the drop is | What you find | Play | Why this one |
|---|---|---|---|
| Hearing about it | A working product whose value shows on screen in minutes, few users, and communities where the buyers gather | `community-launch-bundle` | One launch day across several venues, measurable per venue |
| Hearing about it | A waiting list and a real limit on how many new users the product can take | `gated-beta-release` | Release in batches sized to capacity, and learn from each one |
| First value | People sign up and go quiet in the first week or two | `activation-event-finder` | Find the early action that predicts staying, and what stops people reaching it |
| Coming back, or unknown | People use it, but nobody can say who it is essential for; or the team wants to amplify (referrals, a launch, ads) with no evidence that users would miss it | `must-have-survey` | Every later play amplifies what is already there |
| Unknown | Nobody can say where sign-ups come from, a number moved and nobody knows why, or "word of mouth" is the label for the unknown | `signup-source-ledger` | You cannot grow a channel you cannot see |
| Spreading | Users send real work to people who are not users yet | `collaboration-loop` | A loop that needs no reward and scales with use |
| Spreading | There is evidence people already recommend it, and the free plan limits a unit they run into | `product-currency-referral` | Pay both sides in the product's own unit, sized against the plans |
| Paying | A free plan exists or is proposed, and nobody knows what it costs or what conversion it needs | `free-plan-economics` | A free plan is an acquisition channel with a running cost |
| Paying | Several individuals at the same companies already use it, and the goal is revenue | `team-cluster-finder` | The organisation is half sold; sell control, one bill and support |
| Any | The team is about to spend on search ads, affiliates or any paid channel | `demand-harvest-check` | Search reaches only people already looking; check before spending |

How to break a tie:

1. A specific decision the user asked about (a free plan, a reward, an ad budget, a team plan) wins: go to the row for that decision, and let its fit check say whether the precondition is missing.
2. Otherwise take the row that matches the biggest drop.
3. If two rows still fit, take the one higher in the table. The plays near the top create the conditions the lower ones need: a referral reward with nothing worth recommending, or a team plan with no clusters to sell to, wastes a quarter. The exception is a fact the user states outright: if they say groups of users at the same companies already exist, the clusters row fits whatever sits above it.

The last row is a gate, not a stage. If paid spend is what the user asked about, `demand-harvest-check` is the play. If paid spend is only part of the plan, run it alongside the chosen play, before any money goes out.

## The order Dropbox ran them in

Useful as a sanity check on sequencing, and as the answer to "how did Dropbox grow". It is not a rule.

| Period | What they did | Play |
|---|---|---|
| April 2007 | Posted a short screencast of a working beta to Hacker News; let users in a batch at a time | `community-launch-bundle`, `gated-beta-release` |
| 11 March 2008 | One launch day across two press outlets and three communities, with a capped invite code at three of the venues; the waiting list went from about 5,000 to 75,000 | `community-launch-bundle`, `gated-beta-release` |
| About 2008 | The first marketing hire ran the "how would you feel without it" survey and an early-adopter tracker | `must-have-survey`, `signup-source-ledger` |
| Early, not dated | The first usability tests: none of five people noticed the tray icon where the product lived | `activation-event-finder` |
| September 2008 | Opened to everyone with 2 GB free and a paid 50 GB plan; beta users kept their extra space | `free-plan-economics`, `gated-beta-release` |
| Around late 2008 | Two-sided referral paying 250 MB to each side, once the friend installed; capped by 2010 | `product-currency-referral` |
| Early 2009 | Paid search cost 233 to 388 dollars per acquisition for a 99 dollar product, and was dropped | `demand-harvest-check` |
| April 2010 | Reported 35% of daily sign-ups from referrals, 20% from shared folders and other viral features, and left the rest unlabelled | `signup-source-ledger`, `collaboration-loop` |
| 2010 to 2012 | Paid storage for finishing the getting-started steps; gated device-maker bonuses on the same steps; ran a campus contest that scored set-up above sign-up | `activation-event-finder`, `free-plan-economics`, `product-currency-referral` |
| October 2011 | Launched a team plan for companies where individuals already used the product | `team-cluster-finder` |

## How to proceed

1. State the diagnosis in two or three sentences, with the evidence.
2. Name the one play and the reason the runner-up lost.
3. Load that skill and run its fit check. If a fit-check row fails, the row itself names what to do instead; give the user that answer, because it is usually the answer they need. Come back to this table only if the row names nothing.
4. Tell the user what the play will not do. Each skill has a section on what the legend gets wrong; use it to set expectations before work starts.
5. Carry the set's two rules into every output. A Dropbox figure is one company's number with a date, never a benchmark for the user. And where a script says the data is too small to read, the answer is to collect more, not to read it anyway.

If the other skills are not installed, say which one is needed and give the user the diagnosis and the first three steps from memory of this table, clearly marked as a summary.

## Sources

Each skill lists its own sources with links. The four that most of the set rests on:

- Drew Houston, Startup Lessons Learned slides, April 2010: https://www.slideshare.net/slideshow/dropbox-startup-lessons-learned-3836587/3836587
- Dropbox's Y Combinator application, Summer 2007: https://www.ycombinator.com/apply/dropbox
- Drew Houston, Dropbox blog, public launch post, 11 September 2008: https://blog.dropbox.com/topics/company/dropbox-launches-to-the-public
- Dropbox, Inc. Form S-1, 23 February 2018: https://www.sec.gov/Archives/edgar/data/1467623/000119312518055809/d451946ds1.htm
