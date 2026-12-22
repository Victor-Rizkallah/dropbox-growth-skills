# Activation-gated reward design

Read this at step 7 of the procedure: the user wants to reward onboarding steps, a habit, or a partner's customers, and an activation definition exists (tested, or clearly labelled as untested).

## What Dropbox documented

Mechanics only. Dropbox never published the effect of any of these.

| Reward | What triggered it | Size | Source and date |
|---|---|---|---|
| Get Started checklist | Completing five of six listed steps | 250 MB, once | CBS MoneyWatch, August 2010, and a March 2011 forum post; amount confirmed by Dropbox's own guide, 21 November 2011 |
| Space Race (schools) | A student signing up and installing earned the school 1 point; completing the Get Started guide earned 2 | School-wide bonus space up to 25 GB for two years | Dropbox blog and TechCrunch, 15 October 2012 |
| Samsung Galaxy Note II and Galaxy Camera | Buying the device and completing the get-started guide | 50 GB for two years | Press release reproduced by Engadget, 30 August 2012 |
| Camera Upload | First automatic photo upload, then each further 500 MB uploaded | 500 MB per step, up to 3 GB | Dropbox blog, 23 February and 21 June 2012 |

Kirigin (November 2013) gave the reason for tying the Samsung bonus to the tour: only engaged users got it. Against a free plan of 2 GB (Dropbox blog, 11 September 2008), the checklist reward was an eighth of the free allowance and the Camera Upload ladder up to one and a half times it (our arithmetic): small for a one-off act, large for a habit that fills the product.

## Design rules

1. **Trigger on the activation event, never on sign-up.** If the activation definition is "at least k of X within N days", the reward fires when that becomes true. For a checklist, use a k-of-n rule (Dropbox used five of six) so one confusing step does not block the reward, and put the activation event on the list as a required step.
2. **Pay in the product's own unit.** Extra capacity, credits, seats. Free time on a paid plan is a discount, a straight substitute for paying while it lasts: judge it as cash. A unit is worth something only to someone who uses the product, which keeps reward-seekers out and costs the marginal cost of the unit rather than its price. Never cash, gift cards or anything transferable.
3. **Size by the step's value.** Small for a one-off act, larger for a step with a big adjusted gap, largest as a ladder for a habit. Keep any single reward, and the total a user can earn, below what the cheapest paid plan gives, or the reward replaces the upgrade.
4. **Ladder a habit in the Camera Upload shape.** A reward for the first use, an increment per unit of real use (each 500 MB uploaded, each 10 jobs logged), and a cap. The increment should be earned by doing the thing that makes the product more valuable to the user.
5. **Gate partner bonuses the same way.** A device maker, bank or employer bonus unlocks only after the partner's user completes the activation definition, as Samsung's did. Otherwise you pay for dormant accounts.
6. **Publish the terms.** What earns the reward, the cap, the deadline, and that it can be removed for abuse. Show progress in the product ("3 of 5 done").
7. **Do not reward public posts or reviews.** Most platforms restrict incentivised posts and many countries require disclosure of paid endorsements.

## Fraud checks

- **Speed.** Steps completed faster than a person could (all five in 20 seconds) are scripted. Delay the reward until the activation window closes.
- **Duplicates.** Many accounts from one device, payment method or network earning the same reward. One reward per person; for partner offers, one per device serial or purchase.
- **Hollow completions.** Accounts that complete the steps and then do nothing. Track the share of rewarded users active in the retention window; if it falls toward the unrewarded rate, the reward is attracting completions, not users.
- **Reversal.** Reclaim rewards from accounts deleted or banned within the window.

## Cost estimate

Inputs: reward cost per completion C (the marginal cost of the units, not their list price), activation rate without the reward a0, with it a1 (from a holdout), and g, the retention gain for a user pushed over the line. Use the experiment's estimate of g if there is one; otherwise the finder's adjusted gap, which is a correlation and probably optimistic (it is not a bound in either direction).

When the reward is free time on a paid plan, C is not a marginal cost: it is the paid conversions the reward replaces, counted as price x months given x the share of rewarded users who would have paid anyway.

- Cost per 1,000 sign-ups = 1,000 x a1 x C. Everyone who completes is paid, including those who would have anyway.
- Extra activated users = 1,000 x (a1 - a0).
- Extra retained users = 1,000 x (a1 - a0) x g.
- Cost per extra retained user = a1 x C / ((a1 - a0) x g).

Worked example with invented numbers: C = 2.00, a0 = 0.41, a1 = 0.48, g = 0.215. Cost per 1,000 sign-ups = 960. Extra retained users = 1,000 x 0.07 x 0.215 = 15. Cost per extra retained user = 0.96 / 0.01505 = about 64. Most of the spend (41 of every 48 rewards) goes to users who would have activated anyway. Compare the result with what a retained user is worth (see `free-plan-economics`); if g is only an upper bound, say the true cost is higher.

## Measurement

- **Holdout.** Randomly withhold the reward (not the checklist) from 10 to 20% of new users for one full retention window. Compare activation rate and retention between arms. Dropbox never published a holdout for any of these rewards.
- **Success:** activation and retention both higher in the rewarded arm, with the retention difference's interval above zero.
- **Failure:** activation rises and retention does not. The reward bought completions from people who were never going to stay. Stop it or move the trigger to a later, harder-to-fake action.
- Report cost per extra retained user from the holdout, not from the estimate above.
