# Team create: the first real run, and rounds of five

Pablo ran `/asdg-team-create` in a fresh chat of `asdg2-sandbox`, on the product of commit `f2c9590`, in the Claude desktop app. This records what that run showed and the one change it led to.

## What the run showed

```mermaid
flowchart TD
    P["asdg2-sandbox ASDG<br/>project chat"] --> L["asdg2-sandbox ASDG Team Lead"]
    L --> A["Round 1: 01–05 started"]
    L --> B["Round 2: 07, 09, 10 started;<br/>06 and 08 denied"]
    L --> C["Round 3: 11 and 12 started"]
```

*One typed command; the lead worked through three rounds without further input.*

- **The tree is as designed.** The project chat started the lead, and the lead's role chats are listed under it, all in the project folder. Each role chat reported its role and kept the title it was given.
- **The app ran at most five started chats at once.** The lead's first round asked for twelve; the app accepted 01–05 and refused the rest. When those five went idle, the app woke the lead, which started the next ones, and again for the last two.
- **A chat can start chats on a wake-up turn.** Earlier pages of the old Create team skill say the app refuses that; this run shows otherwise.
- **Two starts were denied by the app's Auto-mode permission check**, 06 POC and 08 Specs. The lead did not retry them and named the command that adds them. No reason was given for the denial.
- **No name followed the command**, so the nickname was the folder name.

## The change

The skill said to stop at the first refused start. The lead did better than its instructions by working in rounds. [Team members create](../../asdg/skills/asdg-team-members-create/SKILL.md) now says so: start at most five missing roles, end the turn, continue when the app wakes the chat, and skip a refused or denied role instead of retrying it. A wake-up continues the same run and needs no new authorization.

## What was checked

| Check | Result |
| --- | --- |
| New test `test_members_are_started_in_rounds_of_five` | Fails on the `f2c9590` page; passes now |
| Full product test suite | 404 run, none failed, 14 skipped: the 403 of the last record plus the new test |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; two receipts appended, manifest refreshed |

## The second run, with the change

Pablo archived the first team and ran `/asdg-team-create` again in a fresh chat, on commit `da9ad58`. The session data shows all twelve role chats started by the lead in three rounds, 01–05, 06–10 and 11–12, in about one minute, with no start denied. He called the result "perfect".

**Corrected later the same night.** This section first said that nothing was typed after the command. That was wrong: Pablo sent a message to the project chat three seconds before the app carried out the last two starts, which gave the lead a fresh allowance. Teams 2 and 3, run without such a message, each stopped at ten. The [step program record](2026-11-25-team-members-step-program.md) has the evidence.

## What is not done or verified

- **06 and 08 stayed missing in the first run**; `/asdg-team-members-create` typed in a lead, to add missing roles, has not been tried.
- **The five-at-once limit comes from the lead's report** of the app's refusal. It was not found in Anthropic's documentation. The app's own wording was read later; see the step program record.
- **The old Create team pages still describe the app's limits wrongly.** They were left alone.
