# Where the referral ask goes

Read this at step 6 of the procedure. It turns Dropbox's three placements into an inventory for the user's product, with drafted copy and a test for each.

## What Dropbox did, and what is known about effect

| Placement | Evidence | Published effect |
|---|---|---|
| The moment the user runs out (space full) | Kirigin, 2013: users were prompted to refer when deep into the product and out of space, not at sign-up | None |
| The getting-started tour | Kirigin: the tour introduced referrals; Dropbox blog, November 2011: finishing the tour paid 250 MB. Press in 2010 and 2011 describe five of six steps for 250 MB | None |
| A P.S. line in transactional and collaboration emails ("P.S. Get extra space free"), for example the notice that someone joined your shared folder | Kirigin ranked it the single biggest boost to referrals when normalised by effort | None. The ranking is per unit of effort, not an absolute size, and no lift figure was ever published |

Two cautions travel with this table:

- Kirigin also said Dropbox was conservative with messaging, and that users mostly learned of referral promotions through broader messages. The placements were few and quiet, not a campaign.
- A 2014 vendor blog shows undated screenshots of an invite step as the last of six sign-up steps. That conflicts in emphasis with "not at sign-up". Both may have existed in different years or flows. Do not cite either as the rule; test it.

Kirigin's ranking is the reason to build the P.S. inventory first: it is the cheapest placement to ship, it rides on messages users already open, and it can be tested with a simple random holdout on each send.

## 1. Need-moment prompts

List every limit on the free plan and every point where a user meets it. For each, record:

| Limit | Warning point | Block point | Who sees it per month | Upgrade shown today? | Referral ask (draft) |
|---|---|---|---|---|---|

Rules:

- Ask at the block point and at a warning point shortly before (for example 90% of the allowance). The block is when the reward is worth most.
- Show the upgrade and the referral side by side. The referral is the route for users who will not pay yet; it should not hide the upgrade from those who would. Put the upgrade first for accounts with paid intent signals (visited pricing, team size, heavy use) and the referral first for the rest. This is a design recommendation, not something Dropbox published; test the order.
- Say what the friend gets as well as the sender, in the plan's own units, and state the cap and the qualifying action in one line.
- After a user reaches the cap, stop showing the ask at that moment.

Draft pattern (adapt the units and voice):

> You're out of <unit>. Upgrade to <plan> for <paid allowance>, or invite a friend: when they <qualifying action>, you both get <reward> (up to <cap total>).

## 2. Getting-started step

If the product has an onboarding checklist, add "Invite a friend" as one step in a k-of-n checklist, so it is optional, and pay a separate small reward for finishing the checklist. Dropbox's tour paid for completing five of six steps. The tour reward should be paid on activation steps, not on the invite step alone; otherwise users invite to finish the list. If the product has no checklist, `activation-event-finder` builds one; without it, place the invite step after the user has completed the core action once.

## 3. P.S. inventory

List every message the product already sends to existing users:

| Message | Trigger | Sends per month | Opened by | Fits a P.S.? | Draft P.S. |
|---|---|---|---|---|---|

- Include transactional messages (receipts, usage summaries, password-free notices such as "export ready") and collaboration notifications (someone joined your project, commented, shared with you).
- Leave out security messages (password reset, sign-in alerts, billing failures). A promotion there looks like phishing and dilutes the warning.
- Only messages to existing users. A P.S. on a message to a non-user (a share invitation) turns it into a commercial message in many jurisdictions; the collaboration invite itself carries the product, which is enough.
- One line, after the signature, in the plan's units: "P.S. Get <reward> free: invite a friend to <product>." Link to the referral page with the placement tagged.

## Testing each placement

- **Metric:** completed referrals (friend reached the qualifying action) per 1,000 exposures, by placement. Secondary: unsubscribes and complaints for email placements; upgrade rate at need moments, so a referral ask that pulls people away from paying is caught.
- **Design:** for the P.S., randomise per send or per user (half get the line); for need-moment prompts, randomise per user. Keep a 10% no-ask holdout for the whole programme if the user wants an incrementality read later.
- **Sample size (two-sided test, 5% significance, 80% power):** exposures per arm is about 16 x p x (1 - p) / (p x d) squared, where p is the baseline rate and d the relative lift worth detecting. At 2 completed referrals per 1,000 (p = 0.002) and d = 0.3, that is about 16 x 0.002 / (0.0006 squared), roughly 89,000 exposures per arm. If the user's volume cannot reach it within 8 weeks, say so and test a larger change or pool placements.
- **Failure:** no difference in completed referrals per 1,000 at the planned sample, or a rise in unsubscribes, or a fall in upgrades at the need moment greater than the margin agreed before the test.
