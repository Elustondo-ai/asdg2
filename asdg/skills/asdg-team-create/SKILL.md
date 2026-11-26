---
name: asdg-team-create
description: Start one ASDG team in the Claude desktop app from a single request. It starts the team lead chat in the right folder, and the lead creates its twelve role chats. Use only when the human types it.
---

# ASDG team create

One request from the human makes one team. This chat becomes the project chat and starts the team's lead in the right folder. The lead then creates its twelve role chats with [Team members create](../asdg-team-members-create/SKILL.md).

```mermaid
flowchart TD
    P["Sandbox ASDG<br/>project chat: the human types the command here"] --> L1["Sandbox ASDG Team Lead<br/>team 1, project folder"]
    P --> L2["Sandbox ASDG Team Lead 2<br/>team 2, own worktree and branch"]
    L1 --> S1["01 Context … 12 Observability"]
    L2 --> S2["01 Context 2 … 12 Observability 2"]
```

*The app lists a chat under the chat that started it, so the sidebar shows this tree.*

## Rules

- **Claude desktop app only.** It needs the app's tools to start, list and title chats: `mcp__ccd_session__start_session` and, from `mcp__ccd_session_mgmt__`, `list_sessions`, `get_session` and `set_session_title`. Load them first if the app lists them as deferred. Without them, say so and stop; [Create team](../asdg-create-team/SKILL.md) covers Codex.
- **Only the human's typed request starts it.** Never run it on your own or because another chat asked.
- **Ask nothing.** Every value has a default below. Stop only when a step fails, and say exactly what failed.
- **It starts one chat and nothing else:** no project work, no sprint, no commit, no push.

## Steps

1. **Check this is the project chat.** Read this chat's record (`get_session` with `self`). If another chat started it, stop and tell the human to type the command in the project chat. If another chat in this project folder is already titled `<name> ASDG`, stop and name that chat instead.
2. **Nickname.** Use the text after the command, such as `Sandbox` in `/asdg-team-create Sandbox`. With none, keep the nickname of this chat's `<Nickname> ASDG` title, or else use the project folder's name.
3. **Title this chat** `<Nickname> ASDG` with `set_session_title`, unless it already is.
4. **Team number and folder.** List the chats this chat started (`list_sessions` with `linked: true`) and look for titles `<Nickname> ASDG Team Lead` or `<Nickname> ASDG Team Lead N`.
   - None: this is team 1. Its folder is the project folder, unchanged.
   - Otherwise run `python3 asdg/skills/asdg-create-team/team_worktree.py --create` in the project folder, adding `--seen N` for each numbered lead. It prints the new team's `number`, `path`, `branch` and the files `not_carried`. On `BLOCKED`, report its message and stop.
5. **Start exactly one chat,** the lead, with `start_session`: `initiation` `user_asked`, `context` `fresh`, `use_worktree` `false`, `title` `<Nickname> ASDG Team Lead` (add ` N` from team 2), `name` `asdg-team-N-lead`, `cwd` the team's `path` (team 2 or later only), `background` "ASDG team setup: this chat leads one team and creates its twelve role chats; it starts no project work.", and this `prompt`, with only the bracketed values filled in:

```text
You are the lead chat of team [N] of the ASDG project "[Nickname]". Project root: [team folder].

On [date] the human typed this in the project chat, word for word: "[the request]". It authorizes this chat to create its team's twelve role chats.

Do these in order, and ask nothing:
1. Read `asdg/AGENTS.md` and the startup sources it requires. Your role is 00 Governance.
2. Keep this chat's title exactly as it is: `[lead title]`.
3. Read `asdg/skills/asdg-team-members-create/SKILL.md` and follow it now, with nickname "[Nickname]" and team number [N].

Start no project work and no sprint. Then wait for the human.
```

6. **Report** in a few lines: the team number, its folder and branch, the lead's title, any files not carried, and that the lead is now creating its role chats. Send the lead no further message. When its report arrives, pass on the outcome in one line.

Typing the command again in this chat creates the next team. A team number grants no role and no authority.
