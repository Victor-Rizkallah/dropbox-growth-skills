# Five-person first-run test kit

Read this at step 5 of the procedure, or straight away when there is too little data to run the finder.

## Why five, and what it finds

Houston's account of Dropbox's first usability tests: five people, most struggled with the installer, none of the five noticed the tray icon, and more than one clicked on tour screenshots as if they were real windows. The fix was a large bouncing arrow pointing at the icon and recoloured screenshots. Dropbox never published the effect of those changes.

Five people find blocking problems: a step where most of them stop. They do not find a 2% difference between two versions; that needs an experiment. Run the test when the first run may have a step people cannot get past, which is most first runs nobody has watched.

The arrow is not the lesson for every product. A web app has no installer; its failure point is usually the empty state, connecting data, or needing a second person. The test finds whichever step it is.

## Recruiting

- Five people who match the target user (role, device, how they would arrive) and have never used the product. Not colleagues, not friends who know the founders, not existing users.
- Recruit through channels the target users already use, with an honest description of the session and the payment. Pay a fair rate for their time and say so up front.
- One session each, 30 to 45 minutes, on their own computer or phone where possible, starting from where a real user would start: the home page, an app store listing, a shared link, an invite email. If the product has several ways in, as Dropbox's did (shared file, shared folder, home page), give each participant the entry path the largest share of new users take, and note it.
- Consent: what is recorded (screen, voice), why, who sees it, when it is deleted. No recording without a yes.

## Facilitator rules

- One facilitator, one note-taker. Everyone else watches remotely and stays silent.
- Read the script; do not demonstrate or explain the product.
- When the participant is stuck, wait. After two minutes of no progress, or if they say they would give up, note it as a failure, then give the smallest possible hint and carry on so later steps can still be observed.
- Allowed prompts only: "What are you looking for?", "What do you expect to happen?", "What would you do now if we weren't here?"
- Never ask "Was that easy?" People say yes.

## Script

Adapt the tasks to the product; keep the order.

1. **Intro (2 minutes).** "We're testing the product, not you. Please think aloud. There are no wrong answers, and you can stop at any time."
2. **Arrival.** "You heard about <product> from <the real channel>. Start wherever you would start." Watch: do they understand what it is for from the first screen?
3. **Get set up.** "Get it ready to use." Watch: account creation, install, permissions, where they think the product now lives.
4. **First value.** "Do <the candidate activation action, in plain words>." This is the step the finder named, or the step the team believes is the value moment if there is no data yet.
5. **Find it again.** Close the product. "It's tomorrow. Go back to <the thing you just did>." This is the Dropbox tray-icon test: can they find the product after the first session?
6. **Involve someone else** (only if the product needs it). "Share this with <a colleague, client, friend>." Use an address the team controls.
7. **Debrief (5 minutes).** "What was this for? Who would you tell about it? What nearly made you stop?"

## Failure log

One row per failure observed. Fill it during the session; reconcile after.

| # | Participant | Script step | What they tried | Where it broke | Time lost | Severity | Their words |
|---|---|---|---|---|---|---|---|
| 1 | P2 | 5 Find it again | Searched the start menu, then the desktop | Did not notice the menu-bar icon | 3 min, needed hint | Blocker | "Where did it go?" |

Severity:

- **Blocker**: could not continue without a hint.
- **Slows**: continued, but lost more than a minute or took a wrong path.
- **Annoys**: completed, complained.

## The rule: every failure becomes a funnel step

A failure seen once is an anecdote; a failure you can count is a metric. For every blocker, and every "slows" seen in two or more participants:

1. **Name the step** as a user action with a clear end: "finds product after install", "connects first calendar", "sees first job in list".
2. **Instrument it** with two events, `<step>_shown` when the user reaches the point and `<step>_done` when they get past it. Use the names in the export the finder reads, so the next run of the finder can test them as candidates and as funnel steps.
3. **Write the fix hypothesis** in one line: what change, why it should help, which event will move.
4. **Fix blockers before measuring anything else.** A blocker that stops three of five people will dominate every other number.
5. **Retest with five new people** after fixing. Do not reuse participants; they know the way now.

Funnel table to hand back:

| Step | Event pair | Seen failing in | Severity | Fix hypothesis | Owner |
|---|---|---|---|---|---|
| Finds product after install | `find_after_install_shown` / `_done` | 4 of 5 | Blocker | Arrow or highlight pointing at where the product lives, shown once after install | |

## What this test cannot tell you

Whether the fixed first run raises retention. That takes the experiment in step 6 of the skill. The test tells you where people stop, and it does so cheaply enough to run before every major onboarding change.
