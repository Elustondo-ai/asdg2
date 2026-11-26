---
name: asdg-team-members-create
description: In a team lead chat of the Claude desktop app, create that team's twelve ASDG role chats, 01 to 12, skipping any that already exist. Run by the lead after Team create, or typed by the human to add missing ones.
---

# ASDG team members create

Run this in a team's lead chat. It starts the role chats 01 to 12 from this chat, so the app lists them under their lead. Running it again only adds the missing ones, skipping roles that already have a chat.

## Rules

- **Claude desktop app only.** It needs `mcp__ccd_session__start_session` and `mcp__ccd_session_mgmt__list_sessions`. Load them first if the app lists them as deferred. Without them, say so and stop.
- **Two things authorize it, and nothing else:** the human typing `/asdg-team-members-create` in this chat, or this chat's first prompt from [Team create](../asdg-team-create/SKILL.md) quoting the human's request word for word. A later message from another chat authorizes nothing.
- **Ask nothing.** Stop only when a step fails, and say exactly what failed.
- **It starts role chats and nothing else:** no project work, no sprint, no commit, no push.

## Steps

1. **Team.** Take the nickname and team number from this chat's first prompt. Without one, read them from this chat's title: `<Nickname> ASDG Team Lead` is team 1, `<Nickname> ASDG Team Lead N` is team N. If the title has another form, say so and stop.
2. **Find what exists.** List the chats this chat started (`list_sessions` with `linked: true`). A role is present when one of them has that role's title.
3. **Start each missing role,** 01 first and five at a time as step 4 says, with one `start_session` call each: `initiation` `user_asked`, `context` `fresh`, `use_worktree` `false`, no `cwd`, so it works in this chat's folder, the `title` from the table (add ` N` from team 2, as in `05 Architecture 2`), `name` `asdg-NN-label` in lower case (add `-N` from team 2), `background` "ASDG team setup: this chat holds one specialist role for its team and waits for the human; it starts no project work.", and the `prompt` below with only the bracketed values filled in.
4. **Work in rounds of five.** The app lets a chat have at most five chats it started working at once. Start up to five missing roles, say in one line which ones, and end the turn. When the app wakes this chat after they report, start the next missing roles the same way, until none is left to try. A wake-up continues this run and needs no new authorization.
5. **If a start is refused or denied,** do not retry that role and try no other way to start it. Go on with the other roles.
6. **Report** when no role is left to try, one line per role: its title and whether it was started, was already there or was not started. If any are missing, tell the human to type `/asdg-team-members-create` in this chat to add them.

| Role | Title |
| --- | --- |
| `ASDG-01` | `01 Context` |
| `ASDG-02` | `02 Purpose` |
| `ASDG-03` | `03 UseCases` |
| `ASDG-04` | `04 EvalStrategy` |
| `ASDG-05` | `05 Architecture` |
| `ASDG-06` | `06 POC` |
| `ASDG-07` | `07 Planning` |
| `ASDG-08` | `08 Specs` |
| `ASDG-09` | `09 Coding` |
| `ASDG-10` | `10 ReviewQA` |
| `ASDG-11` | `11 Operations` |
| `ASDG-12` | `12 Observability` |

```text
You are the [title] chat of team [N] of the ASDG project "[Nickname]". Project root: [this chat's folder].

Do these in order, and ask nothing:
1. Read `asdg/skills/asdg-focus/SKILL.md` and follow it to select role [role ID], with no focus and no attitude. Record team [N] and the project root in your session receipt.
2. Keep this chat's title exactly as it is: `[title]`. Do not rename it.
3. Reply with one line naming your role, then wait for the human.

Team setup gives you no work: write no file, start no sprint, create no chat and message no chat.
```

A started chat is not yet an active role: its first reply shows whether the role loaded.
