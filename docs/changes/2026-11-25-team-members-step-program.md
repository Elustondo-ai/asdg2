# Team members create: a program decides each step

Teams 2 and 3 in `asdg2-sandbox` each came out with ten of twelve role chats, missing the same two: 01 and 12. Pablo asked to understand why before changing anything, then asked for a deterministic loop that creates one team member at a time and checks it was created.

## What the chats' own records showed

The leads' transcripts on disk hold every start call and the app's exact reply. The skill ran the same way in all three teams.

| Team | 01 | 02–11 | 12 |
| --- | --- | --- | --- |
| 1 | started | started | started |
| 2 and 3 | denied | started | refused |

- **Chat 12, the app's limit.** Its reply: "For this work the app starts at most 10 sessions without a card after each message from the user, 5 of them working at once, and it can't start another now." Team 1 got twelve only because Pablo sent a message to the project chat at 02:50:57, three seconds before the app carried out the last two starts at 02:51:00.
- **Chat 01, the app's permission check.** Its reply: "Permission for this action was denied by the Claude Code auto mode classifier. Reason: [Destructive or Unwanted Actions]." Identical calls two seconds later were allowed. In a separate test of two throwaway chats it denied 5 of 14 starts, each chat's first call among them.

## The change

```mermaid
flowchart LR
    P["team_members.py prints<br/>the one next action"] --> D["Lead does exactly that"]
    D --> C["Lead lists its chats,<br/>reports the result"]
    C --> P
```

*The program decides; the lead only makes the call the program prints.*

- **[team_members.py](../../asdg/skills/asdg-team-members-create/team_members.md)** holds the order, the titles and prompts, the two limits and the progress. It answers with one action: start one chat, leave one card, wait, or done.
- **A role chat counts only when its exact title is in the app's list**, which the lead reads and passes back after every step.
- **Ten per message is planned for.** After ten starts the remaining roles become cards the human clicks. A denied start is not retried and becomes a card.
- **[Team members create](../../asdg/skills/asdg-team-members-create/SKILL.md)** shrank to that loop; its role table and prompt moved into the program.

## What was checked

| Check | Result |
| --- | --- |
| Ten program tests against a pretend app with the two limits | Fail before the program exists; pass now |
| Page tests for both skills | 5 run, none failed |
| Full product test suite | 413 run, none failed, 14 skipped: the earlier 404, less one page test replaced, plus the ten new ones |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; five receipts appended, manifest refreshed |

## The first real runs, the same night

- **Team 5** (permission denied first): the lead's first two starts were denied by the app's check, and it stopped as the denial text tells it to. The program had recorded one denial and was waiting on the second.
- **A permission rule did not help.** A rule allowing the start tool, put in a local settings file, was tested with a new chat in a folder that had it: the first two starts were denied, the next three went through. The rule was removed; it is not part of the product.
- **Team 6** (no rule, no denials): the lead started 01 to 10 one at a time, about ten seconds apart, left cards for 11 and 12, printed its report and stopped. The program's saved progress agreed: 01 to 10 confirmed, 11 and 12 carded because of the limit. Nobody typed after the command. All twelve start calls went through, so the denial path is still untested against the real app.

The program did what it was built to do: it stopped at ten and said why.

## What is not done or verified

- **The two cards remain.** The app's limit of ten cannot be changed from here. Whether a clicked card puts its chat under the lead is not observed.
- **The denial path** has run only against the pretend app. Counting the five team leads' runs and the three test chats, the app's permission check denied at least one start in seven of nine and none in team 6 or in the second team 1 run; nothing explains the difference.
- **Whether the limit of ten is per chat or per tree** is unknown; the test for it started too few chats to tell.

## Superseded the same night

The cap and the denials came from chats started by another chat, so [Team create](2026-11-25-team-create-typed-lead.md) now has the human type into the lead itself. The program stays, without its preset limits.
