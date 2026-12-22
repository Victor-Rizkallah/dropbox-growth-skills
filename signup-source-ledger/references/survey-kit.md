# Survey kit: "how did you first hear about us" and the early-adopter tracker

Read this at steps 3 and 6 of the procedure. It gives the two questions, the answer codes the script accepts, how to code free text, and how to read the monthly tracker.

## Question 1: where they first heard

Ask once, in the product, within the first session after sign-up, optional, one screen:

> How did you first hear about <product>?

Offer these options in a random order (except the last two, which stay at the bottom), plus a free-text "Other":

| Code for the script | Option shown |
|---|---|
| friend_or_colleague | A friend or colleague told me about it |
| shared_with_me | Someone shared a file, project or link with me |
| referral_invite | I got an invite or referral link |
| search | I searched online |
| ad | I saw an ad |
| press_or_review | An article, review or newsletter |
| social_media | A social media post |
| community_or_forum | A community, forum or event |
| ai_assistant | An AI assistant recommended it (ChatGPT, Perplexity or similar) |
| partner | Through another product or company we use |
| other | Other (please say) |
| dont_remember | I don't remember |

Rules:

- Ask "first heard", not "why did you sign up": the question is about the source, not the motive.
- Do not prefill from tracking. If the user arrived with a referral code, still ask; the comparison between what tracking says and what people say is the point.
- Code the free-text "Other" answers into the list before counting. Two people code a sample of 50 independently; if they disagree on more than 1 in 10, tighten the definitions and recode. Answers that fit no code stay "other".
- If only one coder is available (for example an assistant working alone), code everything once, then re-code a random sample of 50 blind, without looking at the first codes, after a break or in a fresh session; better still, ask the user to code that sample. Report the share of the sample on which the two codings agree, and treat the coding as unsettled below 9 in 10.
- ai_assistant is not person-to-person. In the ledger, AI assistant referrers (chatgpt.com and similar) map to organic_search.
- Record the number of new users who were shown the question (`--asked`), so the response rate can be read.
- Count the same cohort of sign-ups as the ledger period you compare with. A survey from March against a ledger from June compares different people.

Person-to-person, for the script, is the sum of friend_or_colleague, shared_with_me and referral_invite. The tracked counterpart is referral_code plus in_product_share in the ledger. The gap is the survey's estimate of untracked word of mouth.

## Question 2: the early-adopter tracker (Sean Ellis)

Ellis said in 2024 that during his months at Dropbox he repeatedly asked segmented lists of early users which of two statements described them, and that the answers moved from 90% early adopter to mostly pragmatic over six months. He gave no sample sizes. The question below follows his two answers; the wording of the stem is ours.

> Which best describes you?
> - I like to be among the first to try new technology
> - I only try new things when they are useful to me

Run it monthly on that month's new sign-ups (not on all users, or the old cohort hides the shift).

| Month | Asked | Answered | Early adopter | Pragmatist | Early-adopter share | 95% interval |
|---|---|---|---|---|---|---|

Reading rule:

- A month needs at least 50 answers before its share is read; below that, pool two months.
- Compute the share with a Wilson 95% interval (the same interval the script uses; any statistics package gives it).
- The crossover is the first month whose whole interval sits below 50%. Before it, positioning can lead with the technology; after it, lead with the use: what the product saves or fixes for someone who does not care how it works.
- Read it next to the ledger. A shift towards pragmatists while person-to-person sign-ups hold up means word of mouth has moved from enthusiasts to ordinary users, which is the shift Ellis described among Dropbox's early users.

## Reading the survey honestly

- People remember the last memorable touch. A user who saw an ad, then heard from a friend, says "a friend".
- Low response rates lean towards engaged users, who are likelier to have come through a friend. Below 20%, say the estimate is probably high.
- The survey estimates where people say they heard, not whether any programme caused the sign-up.
