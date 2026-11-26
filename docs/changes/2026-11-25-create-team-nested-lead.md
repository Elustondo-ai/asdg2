# Create team: the new lead stays nested and starts its twelve members

## Why

The user tested how the Claude desktop app's sidebar nests sessions. A chat's sessions appear beneath it, and several children can sit under one parent. The product's Create team rule had the calling chat detach each new team lead to the top level, and the lead was forbidden to start its own twelve members. That rule was built on an earlier observation that a team started from another lead appeared under that lead. The user asked for the simpler layout: the new lead stays nested under the calling chat, and the lead starts 01–12 beneath itself.

## What changed

```mermaid
flowchart LR
    L1["Calling chat<br/>team 1 lead"] -- "starts" --> L2["Team 2 lead<br/>nested, not detached"]
    L2 -- "starts 01–12<br/>on the user's first message" --> S["01–12 of team 2"]
```

- `asdg/skills/asdg-create-team/numbered-teams.md`: "Who starts the chats" now keeps the lead nested, removes the detach step, and has the lead start its twelve members when the user first sends it a message. Its closing note records the sidebar test.
- `asdg/skills/asdg-create-team-admin/SKILL.md`: an admin team's lead stays nested under the calling chat instead of being detached.
- `asdg/tests/test_numbered_teams.py` and `.md`: the test now asserts the nested wording and that `detach_session` is gone.

No commit or push was made.

## Checks

- `python3 -B -m unittest discover -s asdg/tests -p test_numbered_teams.py`: 8 tests, OK, after one fix to my own assertion. The first run failed because the word "detach" still appeared in "does not detach".
- `python3 -B -m unittest discover -s asdg/tests`: 398 tests, OK, 14 skipped.
- `python3 -B -m unittest discover -s asdg2/tests`: 7 tests, OK.
- `python3 asdg/scripts/check.py --integrity`: PASS after recording.

The skip count was not compared with the previous record.

## Not done or not verified

- A lead starting its own twelve members has not been observed end to end. The sidebar test started twelve sessions from one chat, but the lead-starts-its-members path itself has not run.
- The app refuses chat starts during a turn that another chat's message began. The new rule avoids that by starting the members on the user's first message, so this still needs a real run.
- `numbered-teams.md` is about 70 nonblank lines, over the 50-line limit in the workshop's `AGENTS.md`. This was already true before this change and was not fixed here.
