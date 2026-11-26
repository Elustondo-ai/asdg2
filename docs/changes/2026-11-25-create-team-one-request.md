# Create team in Claude: one request in the project chat makes the whole team

After `0e216a5`, the project chat started the team lead and then sent Pablo to the lead to ask again for its twelve role chats. Pablo asked for one request to be enough.

A test the same evening showed why the lead had refused a relayed request: ASDG's own rule, not the app. ASDG let only the human's own Create team request authorize chats, and a message from another chat did not count.
Pablo then showed the app allows it: in `asdg2-sandbox` a chat started session B, and B started session C on its first turn, which A's message had begun. The one refusal seen came on an automatic follow-up turn after a batch of ten.

## The rule now

```mermaid
flowchart TD
    U["You: /asdg-create-team<br/>in the project chat"] --> P["Project chat starts the lead,<br/>quoting your request"]
    P --> L["Lead activates, then creates 01–12"]
    L -- "if the app refuses" --> G["Lead asks you for go"]
```

*One request, made once, in the project chat.*

- **The project chat quotes the user's request word for word**, with its date, in the new lead's first prompt.
- **That quoted request authorizes the lead's twelve role chats.** No other relayed message authorizes creation.
- **The lead creates its 01–12 right after activating.** If the app refuses those starts, the lead names the missing roles and asks the user to say go in its chat.

Changed: [Create team](../../asdg/skills/asdg-create-team/SKILL.md) (the authorization), [chat creation](../../asdg/skills/asdg-create-team/create-chats.md) (the team tree and the exception for a lead's prompt), [numbered teams](../../asdg/skills/asdg-create-team/numbered-teams.md), and the team test with its [companion page](../../asdg/tests/test_numbered_teams.md).

## What was checked

| Check | Result |
| --- | --- |
| Updated test `test_in_claude_a_project_chat_starts_every_team_lead` | Fails on the `0e216a5` pages; passes now |
| Full product test suite | 398 run, none failed, 14 skipped, matching earlier records; run before a final one-line wording fix in chat creation, after which the team tests and integrity were rerun and pass |
| Workshop tests, `asdg2/tests` | 7 run, none failed |
| Integrity after recording | Pass; five receipts appended, manifest refreshed |

## What is not done or verified

- **A lead creating all twelve on its first turn** has not run yet. Pablo's A → B → C test shows such a turn can start a chat; the go fallback covers a refusal after a batch.
- **A quoted request cannot be verified by the lead.** It accepts one only in the first prompt from the project chat that started it, as the admin team already does for its request.
