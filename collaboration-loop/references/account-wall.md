# Account-wall options

Read this at step 4 of the procedure. For each share action, decide what a recipient can do before signing up. The wall is the main lever on the sign-up rate in the loop, and the main risk to the sharer's willingness to keep sharing.

## What Dropbox's record shows

- Joining a shared folder needed an account: to sync or edit the folder, the recipient had to sign up. That is a hard wall at the moment the recipient wants to take part.
- Shared links, by the 2018 S-1, worked for anyone, including non-users: no wall for viewing.
- So Dropbox ran both at once, by share type: open for looking, walled for working together. No figures on either were published, and no 2008 to 2012 description of the exact folder-invite flow could be read.

## The ladder

| Rung | Recipient can, without an account | Typical effect on opens | Typical effect on sign-ups per open | Risk |
|---|---|---|---|---|
| 0. Open | View, download, comment | Highest | Lowest: little reason to sign up | Exposure without accounts; the loop leaks |
| 1. Light identity | View; comment or react after entering an email (verified) | High | Low to medium; the email lets the sharer see who responded | Email collection may need consent; treat as a contact, not a lead |
| 2. Wall at contribution | View; must sign up to edit, upload, sync or reply | High | Medium to high: the wall sits where the recipient wants to do something | The common default for collaboration products, and Dropbox's folder pattern |
| 3. Wall at first view, with preview | See a preview (title, first page, thumbnails); must sign up to open | Medium | High per open, fewer opens | Recipients bounce; sharers get complaints |
| 4. Hard wall | Nothing until they sign up | Lowest | Highest per open | Sharers switch to email attachments or another tool |

The "typical effect" columns describe direction only, not measured sizes; no source publishes them, Dropbox included. Measure each in the user's own product.

## How to choose

1. **Start from what the recipient came to do.** If the share asks them to look (a report, a photo set), a wall before viewing punishes the sharer. If it asks them to work (edit, upload, sync), the wall at contribution is where sign-up feels necessary rather than imposed.
2. **Split by share type, as Dropbox did.** A product with both "send for viewing" and "invite to work together" usually wants rung 0 or 1 for the first and rung 2 for the second.
3. **Make the sign-up continue the task.** After the wall, the new user lands in the shared work, not a generic welcome. A recipient who has to find the share again is lost activation.
4. **Watch the sharer, not just the recipient.** The guardrail metric for any wall change is the sharer's share rate in the next 30 days. A wall that raises sign-ups per share but cuts shares can shrink the loop.
5. **Keep a path for recipients who will not sign up.** Rung 0 or 1 for viewing keeps the sharer able to use the product with outsiders; the exposure still carries the brand.

## What to test first

Pick the rung change with the largest number of recipients affected and the smallest risk to sharers, usually one of:

- moving from rung 4 or 3 to rung 2 for "work together" shares (more opens, sign-up kept at contribution);
- moving from rung 0 to rung 1 for "view" shares (adds a way to come back without forcing an account);
- adding "continue where you left off" after the wall (activation, not sign-up).

Randomise per share. Primary metric: activated sign-ups per share sent. Guardrail: the sharer's shares in the next 30 days. Failure: no rise in activated sign-ups per share at the planned sample, or a fall in sharer activity beyond the margin agreed before launch.

## Output for each share action

```
Share action: <name>
Recipient came to: <look | work together>
Current rung: <0 to 4>
Proposed rung: <0 to 4>, because <reason>
After sign-up the new user lands on: <the shared item>
Test: <change>, randomised per share, primary <metric>, guardrail <metric>
```
