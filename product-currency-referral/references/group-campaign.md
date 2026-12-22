# Group campaign, modelled on the 2012 Space Race

Read this at step 8 of the procedure, only if users share a verifiable group identity (a school or company email domain, a team, a city). It produces a campaign specification and the cost ceiling to agree before launch.

## What Dropbox ran

- **Dates:** announced 15 October 2012, ran eight weeks; results posted 11 December 2012.
- **Eligibility:** students, professors and others with an eligible school email address. Existing users could join.
- **Points to the school:** 1 point for each person who registered and installed Dropbox; 2 points for each who completed the Get Started guide. Nothing for a bare sign-up.
- **Rewards:** 3 GB for two years on joining; each level the school reached raised the bonus for every racer at that school, up to 25 GB for two years; racers kept the 500 MB-per-referral bonus.
- **Thresholds scaled to school size,** so large schools were not favoured. This was reported by press (TechCrunch and another outlet, seen in search results); the Dropbox post read does not state it.
- **Competition:** leaderboards by athletic conference (Pac-12, SEC, Big Ten) and by country, added 22 October.
- **Participation:** "millions of students from over 6,000 schools", National University of Singapore top. A later piece reportedly said "over 100 universities"; prefer Dropbox's figure.
- **Sequence:** Kirigin places it after the students' referral reward was doubled and before messages to every school address.
- **Never published:** the effect on sign-ups or retention, the share of participants who were new users, the space given out (the results post jokes "a bajillion gigabytes"), and what happened when the two-year bonus expired.
- **Abuse during the race:** a Hacker News user said he bought referrals on Fiverr; a reply warned it could be flagged as referral abuse.

Dropquest (January 2011 and May 2012) was a puzzle hunt across the product and blog: 1 GB for finishing, larger prizes for the fastest. Dropbox reported over 200,000 participants in 2011 at the time (a later post said nearly half a million) and around half a million in 2012. Most participants were existing users, so treat a hunt as re-engagement and feature education, not acquisition.

## Specification to produce

1. **Group identity and verification.** How membership is proven (verified domain email, team invite). Unverifiable groups invite fake members; do not run the campaign on them.
2. **Points.** Only for actions that prove a real, active new user: the qualifying action from the main programme (1 point) and completion of the activation checklist (2 points). Existing users who join earn their group nothing until they bring someone through those steps.
3. **Levels scaled to group size.** Define levels in points per eligible member, not raw points, so a 500-person group and a 30,000-person group race on equal terms. Example: level 1 at 0.02 points per member, level 2 at 0.05, level 3 at 0.10, level 4 at 0.20. Eligible members can be estimated from the domain's verified users at launch times a coverage factor the user supplies; state the estimate.
4. **Rewards.** A small individual reward for joining and a group reward per level that applies to every member. Both expire (Dropbox used two years) so the cost is bounded and users who stay past expiry are on their own merit.
5. **Duration.** Fixed, announced at launch (Dropbox: eight weeks).
6. **Leaderboards.** By rival groupings users already care about (leagues, regions, industries) and by country.
7. **Fraud rules.** Verified membership; points only for activated accounts; the main programme's device and network checks; points removed for accounts inactive at the 90-day review.

## Cost ceiling

Compute before launch, and get it agreed:

```
worst case = sum over groups of (members reaching each level x that level's reward units)
             x unit cost per unit per month x utilisation x months the reward lasts
             + joining reward x expected joiners x unit cost x utilisation x months
```

Show three scenarios: every eligible group at level 1, the expected distribution, and every group at the top level (the true ceiling). Use full utilisation for the ceiling. If the top-level case is unaffordable, lower the top reward or cap the number of groups that can reach it.

Worked example (a made-up product): 400 groups averaging 2,000 eligible members; top-level reward 20 units for 24 months; unit cost 0.01 per unit per month; full use. If every member of every group reached the top level, the cost would be 400 x 2,000 x 20 x 0.01 x 24 = 3,840,000. If 10% of members join and the expected group reaches level 2 (8 units), it is 400 x 200 x 8 x 0.01 x 24 = 153,600. The gap between those numbers is why the ceiling must be agreed in advance.

## Measurement

- New versus existing participants, and the activation rate of campaign-acquired users against other new users.
- A comparison: groups that were not eligible, or the same groups' new-user rate in the eight weeks before.
- Retention of campaign-acquired users at 3 and 12 months, and again after the reward expires.
- Report participation and new users separately. Participation is not growth.
