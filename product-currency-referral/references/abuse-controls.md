# Abuse controls, in cost order

Read this at step 7 of the procedure. Start with the fraud-incentive numbers from `scripts/reward_sizing.py`: what one fake referral earns, what faking costs, and the most one account can gain. Controls exist to keep the first below the second.

## What Dropbox's record shows

- **The main control was the qualifying action.** The referral paid only when the friend installed (Dropbox blog, April 2012). Today's help page adds email verification and marks a referral ineligible if the friend registers on the same computer as the sender (current terms, not a dated copy of the 2008 to 2012 rules).
- **Forum moderators, after 2012, say** installs from a network shared with the referrer are flagged, the desktop app must be installed on a separate computer, and mobile installs do not count. These are moderator statements, not published policy.
- **A cap limited what one account could earn**: 8 GB, then 16 GB of referral space.
- **Abuse still happened.** A referral seller on a bitcoin forum (March 2012), referrals bought on Fiverr (a Hacker News user, October 2012), and an HTC promotion spoofed with a leaked app (April 2012), where The Next Web quoted Dropbox planning to remove the space. One user reported that 22 referred accounts he created in a virtual machine in 2013 were removed after three months with the space; he says the same in 2011 went undetected. These are anecdotes.
- **Why it held up:** storage could not be cashed out, so fraud only paid people who wanted space for themselves, which caps the incentive at the price of the paid plan. Dropbox never published the scale of fraud or any removal figures.

## The control list

Build from the top. Each row is cheaper and more effective than the rows below it.

| # | Control | Stops | Build cost | Notes |
|---|---|---|---|---|
| 1 | Qualify on activation, not sign-up (install on a new device, first real use, verified phone) | Throwaway email accounts | Low, if the activation event is already logged | Rerun the script with the new `fake_cost`; this usually changes the verdict more than any other control |
| 2 | Same-device and same-network checks between sender and friend | Self-referral from one machine or home network | Low to medium | Device identifiers must follow platform privacy rules; network matches produce false positives in offices and dorms, so flag for review rather than auto-reject |
| 3 | Per-referrer cap, stated publicly | Farming beyond a limit | None | Set from the workable range the script prints |
| 4 | Delayed clawback for referred accounts that go inactive | Accounts created only to trigger the reward | Medium | Re-check referred accounts at 90 days (the timing in the one removal anecdote); remove both sides' reward only for accounts with no real use, and only if the terms reserved the right |
| 5 | Non-transferable reward | Resale and fraud rings | None, if decided at design | The script's "cash in disguise" verdict |
| 6 | Public terms | Disputes, and makes 4 enforceable | Low | Reward, cap, qualifying action, ineligible cases, clawback right |

## Signals to capture from day one

Every referral event carries: referrer ID, friend ID, placement, channel, timestamps of invite, sign-up and qualifying action, device and network fingerprints where lawful, and the friend's activity at 7, 30 and 90 days.

## Review

- Weekly: referrers whose completed referrals per week are far above the rest (for example the top 0.1%), and pairs sharing device or network.
- At 90 days: referred accounts with no activity since the qualifying action. Report the clawback rate; if it rises, raise `fake_cost` by moving the qualifying action, not by lowering the reward.

## Terms text to adapt

> Each friend who <qualifying action> using your link earns you both <reward>, up to <cap>. Friends who already have an account, or who sign up on the same device as you, do not count. Rewards cannot be transferred or exchanged for cash. We may remove rewards earned through accounts that are fake, duplicated or never used.

Have counsel confirm the wording for each market before launch.
