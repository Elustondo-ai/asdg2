# Team members step program

`team_members.py` tells a team lead chat the one next step in creating its twelve role chats, and remembers progress. [Team members create](SKILL.md) says when to run it; this page says what it does.

It starts no chat itself: only a chat can, through the Claude desktop app's own tool. The program decides, and the lead carries out one call at a time.

## Use

Run it from the team's folder. Every command takes `--have "<title>"` once per chat the lead has started, read from the app's list.

- `begin --nickname NAME --team N` opens a run: at the lead's first prompt, or when the human types the skill's command.
- `result started|denied|refused|carded|failed` reports what the app answered to the step just printed.
- `woke` is for the turn in which the app wakes the lead because started chats reported.
- `status` prints the report and changes nothing.

Each command prints exactly one action, and the command to run after it.

| Action | What the lead does |
| --- | --- |
| `start` | One call that starts one role chat, with the printed arguments |
| `card` | One call that leaves a card for the human and starts nothing |
| `wait` | Ends its turn with the printed line; the app wakes it later |
| `done` | Gives the human the printed report and stops |

## What it decides

| Matter | Rule |
| --- | --- |
| Order | 01 to 12, one role at a time; the next is handed out only after the last was reported |
| Titles, names, prompts | Fixed in the program: `05 Architecture` for team 1, `05 Architecture 2` from team 2 |
| Exists | A role chat counts only when its exact title is in the `--have` list |
| Five at once | After five starts in a turn it says `wait` |
| Ten per message | After ten starts since the run began, the rest become cards |
| Denied by the app's permission check | Never retried; it becomes a card at the end. After two denials in a row, all the rest become cards |
| Refused by the app | `wait` if chats from this turn are still working; otherwise the ten are taken as used |
| A step nobody reported | Settled from the list: started if its chat is there, otherwise handed out again |
| A new run | Chats that exist are kept; everything else is tried again with a fresh allowance |

The two limits are the app's, in its own words on 25 November 2026: "at most 10 sessions without a card after each message from the user, 5 of them working at once".

## Where progress is kept

`.asdg/cache/team-members.json` in the team's folder. Setup's ignore rules keep that folder out of Git, and each team has its own folder, so teams do not share a file. Deleting it loses nothing that the app's list does not show.

## Exit codes

- `0`: one action, or the status report, was printed.
- `2`: `BLOCKED` on standard error; no run has begun here, or the result word is unknown. Nothing was changed.

## Limits

It cannot see chats or call the app. It trusts the titles and the result word the lead passes. Whether a clicked card places its chat under the lead has not been observed.
Tested by [team members tests](../../tests/test_team_members.md) against a pretend app that applies the two limits.
