# Attribution plan: collaboration sign-ups apart from referral sign-ups

Read this at step 6 of the procedure, and at step 1 if the product has no share log yet. It defines the events that make the loop measurable and the rule that keeps the two loops from being counted twice.

## Why this matters

Dropbox's April 2010 slide could say 35% of daily sign-ups came from referrals and 20% from shared folders and other viral features because each route carried its own tracking. Even so, the 20% was a bundle that was never split, and about 45% had no label. Most teams are worse off: a share link and a referral link land on the same sign-up page, and both get counted as "referral" or both as "organic".

## Events

Every event carries the user or anonymous ID, timestamp, platform and app version.

| Event | Extra properties | Notes |
|---|---|---|
| share_created | share_id, sharer_id, share_type (view or work together), object_type, recipients_count | One per share action |
| share_recipient_added | share_id, recipient_id or hashed email, recipient_is_user | One per recipient; recipient_is_user checked at send time |
| share_opened | share_id, recipient token, anonymous visitor ID | First open per recipient |
| account_wall_shown | share_id, rung, action attempted | So the wall can be tested |
| signup_completed | user_id, share_id (if any), referral_code (if any), utm fields, first-touch token | Carry share_id through the sign-up form and through an app install with a deferred deep link; keep a manual fallback |
| activation_completed | user_id, activation event name | Use the activation event from `activation-event-finder` if it exists |
| referral_line_clicked | notification_type, user_id | For the referral line added to collaboration notifications |

From these, the share log the script reads (`assets/example_shares.csv`) is one join: recipients with their share, sharer, sign-up and activation.

## The precedence rule

A sign-up can carry a share token, a referral code, both, or neither. Pick one rule, write it down, and keep it fixed so weeks can be compared:

1. **Share token present:** source is in-product share (collaboration loop), whether or not a referral code is also present. The work brought them; a referral code on top usually means the sharer also sent their link.
2. **Referral code only:** source is the referral programme.
3. **Neither:** fall through to the other categories (paid, press or launch code, organic search, partner, direct or unknown).

Log both tokens even when the rule picks one, so the rule can be changed later and the overlap counted. Report the overlap (sign-ups carrying both) as its own line. If it is large, the two loops are feeding each other and should be judged together.

## Weekly report

| Week | Sign-ups | In-product share | Referral | Both tokens | Other tracked | Direct or unknown | Activated from share | Activated from referral |
|---|---|---|---|---|---|---|---|---|

- Show shares of total sign-ups with the count beside each, and never fold "direct or unknown" into word of mouth.
- A share of sign-ups is not incremental growth. Some share recipients would have signed up anyway; only a test that changes the share flow measures the loop's effect.
- `signup-source-ledger` reads a sign-up export in these categories with minimum-sample rules; without it, report the table above and mark any week under 100 sign-ups as too small to read.

## Checks before trusting the numbers

- Send a share to a fresh address, sign up through it on web and on mobile (including an app install), and confirm share_id arrives on signup_completed each time.
- Compare the count of signup_completed with share_id against the share log's signed_up count for the same week; they should match within a few percent.
- Check that recipient_is_user is decided at send time, not at report time, or recipients who later signed up will be counted as existing users.
