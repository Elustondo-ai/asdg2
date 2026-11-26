# Each numbered team's own lead starts its chats

Pablo ran Create team a second time from the first team's lead in `agentic-sandbox`, in the Claude desktop app, and the sidebar showed both teams mixed under that one lead: `01 Context`, `01 Context 2`, `02 Purpose`, `02 Purpose 2`, and so on.
This change makes the product say which chat starts a numbered team's chats.

## What was wrong

Team 2 itself was set up correctly: worktree `.claude/worktrees/test1-2`, branch `test1-2`, and all thirteen chats working in that folder, including its own lead, `Sandbox ASDG Team Lead 2`.
But team 1's lead started all thirteen. In Claude a chat is listed under the chat that started it and is archived with it, so team 2 sat under team 1's lead and would have been archived with it. Team 2's lead had no chats under it.
The product invited this. [Ordering](../../asdg/skills/asdg-create-team/ordering.md) assumed every role chat is started from "the team lead chat", which holds only for team 1, and [numbered teams](../../asdg/skills/asdg-create-team/numbered-teams.md) said which folder a team's chats use but not which chat starts them.

## The rule now

```mermaid
flowchart LR
    L1["Calling chat<br/>team 1 lead"] -- "starts, then detaches" --> L2["Team 2 lead<br/>in team 2's folder"]
    L2 -- "Create team, asked there by the user" --> S["01–12 of team 2"]
```

*In Claude the calling chat starts one chat of the new team; that chat starts the rest.*

- **The calling chat starts only the new team's lead**, in the team's worktree, then moves it to the top level of the sidebar with `detach_session`.
- **The user asks for Create team in the new lead**, which finds its own team incomplete and adds 01–12 there, listed under it. The lead cannot do this from its first prompt: the desktop app does not let a chat start chats during a turn that another chat's message began.
- **An admin team's one chat is detached the same way**, so it is not archived with the chat that created it.
- **Codex is unchanged**: the calling chat still creates the thirteen threads.

Pages changed: [numbered teams](../../asdg/skills/asdg-create-team/numbered-teams.md#who-starts-the-chats), which holds the rule, and four pages that now point to it: [Create team](../../asdg/skills/asdg-create-team/SKILL.md), [chat creation](../../asdg/skills/asdg-create-team/create-chats.md), [ordering](../../asdg/skills/asdg-create-team/ordering.md) and [Create team admin](../../asdg/skills/asdg-create-team-admin/SKILL.md). A new test is described in its [companion page](../../asdg/tests/test_numbered_teams.md).

## What was checked

| Check | Result |
| --- | --- |
| New test `test_in_claude_each_team_lead_starts_its_own_chats` | Fails on the old pages; passes now |
| Full product test suite, before recording | 398 run, none failed, 14 skipped |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; six receipts appended, manifest refreshed |

The skipped count matches earlier records. The run count rose by two from the 396 of `6f63ecc`: this change adds one test, and `71faf4d`, committed on this branch by another session during this work, added one to `test_portable.py`.

## What is not done or verified

- **The new route has not been run.** Detaching a lead and creating specialists from it are written from the app's tool descriptions, not observed.
- **The sandbox still shows the bug.** Team 2's chats remain under team 1's lead; nothing there was changed.
- **Nothing is committed or pushed.**
