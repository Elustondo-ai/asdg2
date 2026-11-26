# Two new skills: Team create and Team members create

On 25 November 2026 Pablo spent several hours testing team creation in the Claude desktop app while the existing Create team skill was patched five times. Each patch changed rules spread over five pages, and each sandbox run surfaced another problem. He asked to stop patching and start again with a simple plan, explained first, and then proposed splitting the work into two skills. This change is that plan, as he approved it.

## What the skills do

```mermaid
flowchart TD
    U["Human types /asdg-team-create Sandbox<br/>in a fresh chat"] --> P["That chat becomes Sandbox ASDG<br/>and starts one chat: the team lead"]
    P --> L["Lead runs Team members create"]
    L --> R["Twelve role chats, 01–12, under the lead"]
```

*One request; each skill has one job.*

- **[Team create](../../asdg/skills/asdg-team-create/SKILL.md)** titles the chat `<Nickname> ASDG`, picks the folder (the project folder for team 1, a new worktree and branch from the existing script for later teams), and starts exactly one chat, the lead. Its prompt quotes the human's request word for word.
- **[Team members create](../../asdg/skills/asdg-team-members-create/SKILL.md)** runs in the lead and starts the role chats 01–12, skipping those that exist. Typed again by the human, it adds only the missing ones.

Each page is short, asks nothing, and holds its prompt as fixed text with the chat titles written out, so the agent has little to interpret. Both are for the Claude desktop app only and can be started only by the human's request.

## What else changed

- **Registration:** adapter templates, the package list, the skill index, Help and the test index.
- **Permission:** the [session policy](../../asdg/skills/asdg-focus/session-policy.md) and [runtime contract](../../asdg/00-governance/docs/runtime-contract.md) now name these skills beside Create team as ways the human may have chats created.
- **Dropped:** an uncommitted change that removed two questions from the old skill.

The old Create team skill is untouched and still covers Codex.

## What was checked

| Check | Result |
| --- | --- |
| New tests, `test_team_create.py` | All five fail before the skills exist; all pass now |
| Full product test suite | 403 run, none failed, 14 skipped: the 398 of earlier records plus the five new tests |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; ten receipts appended, manifest refreshed |

## What is not done or verified

- **No real run yet.** Each piece was seen separately on 25 November: chats nest under the chat that started them, a started chat can start a chat on its first turn, and twelve chats started in one go. The whole chain has not run.
- **Two ways now exist in Claude:** the old Create team and these skills. Retiring the Claude part of the old one waits for a successful run.
- **A project chat already in the folder blocks a second one**, so an old `<name> ASDG` chat must be archived before a fresh trial.
