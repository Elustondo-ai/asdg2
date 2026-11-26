# Team create: the chat you type into is the lead

Pablo asked why a skill that created twelve chats in seconds on 23 November could not create ten on 26 November, and answered it himself with three experiments: a plain sentence typed into a fresh chat, such as "create 13 sub sessions", started every chat at once, three times.

## What the records showed

| Who made the starts | Result |
| --- | --- |
| Chats the human typed into: Alice's lead, three of Pablo's tests, and the project chat starting each lead | About 50 start calls, none capped, none denied; twelve or thirteen started within 16 to 26 seconds |
| Leads started by another chat, teams 2 to 9, and my own test chats | Capped at ten chats, or the first starts denied by the app's permission check |

The calls were alike: same fields, and Pablo's 12-agent run even told each chat to select its role through the focus skill. So the length of a prompt, the role instructions in it, and a `cwd` were not the cause. What differs is who made the call. A chat that the human typed into is not limited; a chat that another chat started is. A permission rule in the project's settings did not change that.

## The change

```mermaid
flowchart TD
    H["You type /asdg-team-create Sandbox<br/>in a fresh chat"] --> L["That chat becomes<br/>Sandbox ASDG Team Lead"]
    L --> S["It starts 01 … 12 under itself,<br/>from team 2 in its own worktree and branch"]
```

*No chat starts the lead: the chat you type into is the lead.*

- **[Team create](../../asdg/skills/asdg-team-create/SKILL.md)** refuses a chat that another chat started, finds the next team number from the chats' titles, makes the team's worktree and branch from team 2, titles the chat, and hands over to Team members create in the same chat.
- **[Team members create](../../asdg/skills/asdg-team-members-create/SKILL.md)** is unchanged in shape: a loop that does what the step program prints.
- **[The step program](../../asdg/skills/asdg-team-members-create/team_members.md)** no longer plans for a cap of five and ten. It finds the team's folder from Git and starts the role chats there, keeps one progress file per team, and still waits, retries once, leaves cards and never retries a denied start if the app refuses.
- **The project chat is gone.** Each team's lead is a chat at the top of the sidebar.

## What was checked

| Check | Result |
| --- | --- |
| Eleven program tests, rewritten | Fail on the previous program; pass now |
| Page tests for both skills | 5 run, none failed |
| Full product test suite | 414 run, none failed, 14 skipped: the earlier 413 plus one new test |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; eight receipts appended, manifest refreshed |

## What is not done or verified

- **No lead has run this yet.** A typed chat running these two skills is the next real test.
- **Later teams:** the lead stays in the project folder and starts its role chats in the team's worktree through `cwd`. Alice's run started chats in another folder without trouble, but a worktree has not been tried.
- **A typed message in a chat that another chat started** was never tested. It matters only for the old flow, which this replaces.
- **The old Create team pages** still describe a project chat and a lead started by another chat. They were left alone.
