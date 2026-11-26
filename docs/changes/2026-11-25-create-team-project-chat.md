# Create team in Claude: one project chat above every team lead

Pablo ran Create team in a fresh `asdg2-sandbox` and got the chat he ran it in renamed `Sandbox ASDG Team Lead`, with 01–12 under it. That is not the structure agreed earlier the same evening: one chat at the top that rules every team, a lead per team under it, and each team's role chats under its lead.
The earlier change `93e379e` and its fix `d710cd6` made only teams 2 and later start their own lead; team 1 was still led by the calling chat. The review of `93e379e` did not catch that gap.

## The rule now

```mermaid
flowchart TD
    P["Alice ASDG<br/>project chat"] --> L1["Alice ASDG Team Lead<br/>team 1, clone folder"]
    P --> L2["Alice ASDG Team Lead 2<br/>team 2, its worktree"]
    L1 --> S1["01 Context … 12 Observability"]
    L2 --> S2["01 Context 2 … 12 Observability 2"]
```

*In Claude: one project chat, one lead per team under it, each team's twelve under its lead.*

- **The project chat** is where the user first asks for Create team. It stays 00 Governance, is titled `<Nickname> ASDG`, and leads no team.
- **It starts each team's lead, team 1 included**, in that team's folder. The lead activates and waits.
- **The user asks for Create team in the lead**, which then adds its own 01–12. A lead completes only its own team; new teams come from the project chat.
- **Codex is unchanged**: the calling chat still creates and leads team 1.
- **Projects set up earlier**, whose team 1 lead sits at the top, keep that lead as their project chat.

The rule is the new [team tree](../../asdg/skills/asdg-create-team/create-chats.md#the-team-tree) section. Create team, numbered teams, ordering and the [title contract](../../asdg/skills/asdg-focus/rename-chat.md#team-lead-title) now point to it, and the title contract gives the project chat its title.

## What was checked

| Check | Result |
| --- | --- |
| Renamed test `test_in_claude_a_project_chat_starts_every_team_lead` | Fails on the `d710cd6` pages; passes now |
| Full product test suite | 398 run, none failed, 14 skipped, matching earlier records |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; six receipts appended, manifest refreshed |

## What is not done or verified

- **No project chat has been seen above a lead yet.** The sandbox run showed one chat starting twelve beneath it in one go; the two-level tree with a project chat is still to be tried.
- **`asdg2-sandbox` has the old rule installed**, and its current team was made the old way.
- **Role 06 titled itself `06 Viable POC`** in that run instead of `06 POC`; not addressed here.
