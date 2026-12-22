# Launch-day worksheet

Copy this file for each launch. Every table has one worked row from Dropbox's private-beta launch of 11 March 2008, marked "Dropbox 2008", taken from the sources in the skill. Delete those rows when you fill in your own. Anything not in the sources is marked "not published".

## 1. Gatekeeper and community

| Field | Your launch | Dropbox 2007 (screencast) |
|---|---|---|
| The one reader |  | Y Combinator partners (Houston recalled in 2025 working back from what Paul Graham does all day) |
| Where they read |  | Hacker News |
| Who else there feels the problem |  | Developers syncing files with rsync, SVN, FTP and USB drives |
| The sentence |  | We are making this for the YC partners, who read Hacker News, whose members fight file sync every day |

## 2. Community map

Quote each venue's current rule and link to the page you quoted. Re-check reach for today, not 2008.

| Venue | Overlap with buyers (high / some / none) | Influence on mainstream | Self-promotion rule (quoted, link) | Founder a member? (account age, real activity) | Reach today (evidence) | Native references | In or out |
|---|---|---|---|---|---|---|---|
| Dropbox 2008: Digg | Some (our judgement: tech readers, early adopters) | High (our judgement: others took software advice from them) | Not recorded in sources | Houston had commented on the AACS revolt at the time, on Hacker News | Front page sent "hundreds of thousands" to the site (Houston via Ries) | AACS key, Chocolate Rain | In |
|  |  |  |  |  |  |  |  |

## 3. Demo brief

| Field | Your demo |
|---|---|
| Problem in one sentence |  |
| Before: how people cope today |  |
| Moment of value (what the viewer sees) |  |
| Positioning chosen, and the one you rejected |  |
| Length (3 to 4 minutes) |  |
| One take, real product? |  |
| Call to action and capture URL per venue |  |

Shot list, one line per 30 seconds:

| Time | On screen | Voice or caption | In-joke placed here |
|---|---|---|---|
| 0:00 |  |  |  |
| 0:30 |  |  |  |

## 4. In-joke inventory

Rule: every reference is invisible to an outsider. Test each one on someone outside the community; drop any they ask about.

| Reference | Venue | Why insiders know it | Where it sits | What an outsider sees | Risk |
|---|---|---|---|---|---|
| Dropbox 2008: AACS (HD DVD) key | Digg | Digg's user revolt over the key in May 2007 | Inside the demo files (spotted by viewers the same day) | A string of hex characters | Low; the key was already everywhere |
| Dropbox 2008: TPS report | General tech crowd | Office Space | A document name | An ordinary office document | Low |
|  |  |  |  |  |  |

## 5. Launch-day schedule

All times in one time zone. Worked example: 11 March 2008, Pacific time.

| Time | Owner | Action | Venue | Code or URL |
|---|---|---|---|---|
| Dropbox 2008, about 10:00 | Press | GigaOM post with 200 invitations | GigaOM | om200, getdropbox.com/beta/om200 |
| Dropbox 2008, 10:02 | Press | TechCrunch post, 200 invitations, 5GB free | TechCrunch | Not published |
| Dropbox 2008, 10:05 | Not Dropbox | TechCrunch article submitted to Hacker News | Hacker News |  |
| Dropbox 2008, 10:31 | Founder | New screencast posted, plus Reddit and Digg links, "shameless reddit/digg plug" | Hacker News, Reddit, Digg | getdropbox.com/screencast |
| Dropbox 2008, 11:02 | Employee | 50 invites for Hacker News readers | Hacker News | yc50, getdropbox.com/beta/yc50 |
| Dropbox 2008, 13:25 | Reader | Reports om200 expired | GigaOM comments |  |
| Dropbox 2008, 15:11 | Reader | Reports top of Digg, top of Hacker News, second on Reddit | Hacker News comments |  |
|  |  |  |  |  |

## 6. Code table

Sum of caps for the day must not exceed the new active users the product can absorb that day.

| Venue | Code | Cap | Code URL | Waiting-list URL | Released | Exhausted | Redeemed | Activated |
|---|---|---|---|---|---|---|---|---|
| Dropbox 2008: GigaOM | om200 | 200 | getdropbox.com/beta/om200 | Not published | about 10:00 | by 13:25 | Not published | Not published |
| Dropbox 2008: TechCrunch | Not published | 200 | Not published | Not published | 10:02 | Not published | Not published | Not published |
| Dropbox 2008: Hacker News | yc50 | 50 | getdropbox.com/beta/yc50 | Not published | 11:02 | Not published | Not published | Not published |
|  |  |  |  |  |  |  |  |  |

For your own rows write Released and Exhausted as YYYY-MM-DD HH:MM in one time zone (2027-03-09 10:02). The Dropbox rows are approximate because that is all the sources give.

Save this table as a CSV after the launch and read it with `gated-beta-release` (columns code, venue, cap, released_at, exhausted_at, redeemed, activated).

## 7. Capacity plan

| Item | Your launch | Dropbox 2008 |
|---|---|---|
| Expected list sign-ups on the day |  | "15,000, tops" (TechCrunch's write-up of a 2011 interview) |
| Planning figure (5x expected) |  | Actual: about 5,000 to 75,000 on the list in one day |
| Sum of code caps against daily capacity |  | 450 coded invitations |
| Capture page: static, cached, separate from product servers? |  | Email capture landing page |
| On call, rollback, failure message |  | Four people; servers down at 6am (2010 blog recollection) |

## 8. Objection log

Classes: positioning, adoption barrier, economics, prior art, trust, other.

| Who | Venue | Objection (their words, short) | Class | Response | Changes product or message? |
|---|---|---|---|---|---|
| Dropbox 2007: commenter | Hacker News | Drop the "throw away your USB drive" tagline | Positioning | Houston answered point by point | Not recorded |
| Dropbox 2007: commenter | Hacker News | Corporate laptops block installs; USB works offline | Adoption barrier | Local folder with offline access (Houston's reply) | Not recorded |
| Dropbox 2007: commenter | Hacker News | S3 prices leave no margin | Economics | Freemium model (Houston's reply) | Not recorded |
| Dropbox 2007: commenter | Hacker News | A Linux user could build this with FTP and SVN | Prior art | Background sync on a local folder (Houston's reply) | Not recorded |
| Dropbox 2007: commenter | Hacker News | Why trust one person's server? | Trust | Not recorded | Not recorded |
| Dropbox 2007: commenter | Hacker News | The name has a trademark risk | Other |  |  |
|  |  |  |  |  |  |

## 9. Read-out

| Measure | Value | Source |
|---|---|---|
| Baseline sign-ups on a normal day |  |  |
| Sign-ups on launch day |  |  |
| Combined lift (day minus baseline) |  |  |
| List size before and after |  | Dropbox 2008: about 5,000 and 75,000 |
| Unattributed (no code, no venue URL) |  |  |

Rule: no venue is credited with the spike unless it has its own code or URL. Uncoded venues share the unattributed remainder, and their individual shares are unknown.
