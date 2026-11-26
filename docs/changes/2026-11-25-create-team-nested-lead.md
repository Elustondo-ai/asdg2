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

Committed as `93e379e`; not pushed.

## Checks

- `python3 -B -m unittest discover -s asdg/tests -p test_numbered_teams.py`: 8 tests, OK, after one fix to my own assertion. The first run failed because the word "detach" still appeared in "does not detach".
- `python3 -B -m unittest discover -s asdg/tests`: 398 tests, OK, 14 skipped.
- `python3 -B -m unittest discover -s asdg2/tests`: 7 tests, OK.
- `python3 asdg/scripts/check.py --integrity`: PASS after recording.

The skip count was not compared with the previous record.

## Not done or not verified

- A lead starting its own twelve members has not been observed end to end. The sidebar test started twelve sessions from one chat, but the lead-starts-its-members path itself has not run.
- The app refuses chat starts during a turn that another chat's message began. The new rule avoids that by starting the members on the user's first message, so this still needs a real run.

## Follow-up the same evening

A review in the maintaining session found three problems, fixed in the next commit:

- **Permission.** The rule let the new lead create its twelve chats on the user's first message of any kind. It now does so only when the user asks for Create team in that lead; any other message creates no chat.
- **Second go.** The test chat started ten of twelve, and the app refused the rest on its own follow-up turn. [Chat creation](../../asdg/skills/asdg-create-team/create-chats.md#in-claude) now has the lead name the missing roles and ask the user to say go.
- **This record.** It said no commit was made, and that `numbered-teams.md` was about 70 nonblank lines, over the limit. The change is commit `93e379e`, and the page has 45 nonblank lines. Both are corrected above.

The tightened test fails on the `93e379e` pages and passes after the fix. Full product suite: 398 run, none failed, 14 skipped, matching earlier records; workshop tests: 7 run, none failed; integrity passes after recording.
