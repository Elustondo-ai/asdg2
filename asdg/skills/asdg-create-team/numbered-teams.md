# Numbered teams: one worktree and one branch per team

Use only within [Create team](SKILL.md) or [Create team admin](../asdg-create-team-admin/SKILL.md).

A project has one clone folder. The first team works in it. Every later team gets a number, its own Git worktree inside the clone and its own branch, so teams do not overwrite each other's files.

```mermaid
flowchart LR
    C["Clone folder<br/>team 1, branch sprint-04"] --> W2[".claude/worktrees/sprint-04-2<br/>team 2, branch sprint-04-2"]
    C --> W3[".claude/worktrees/sprint-04-3<br/>team 3, branch sprint-04-3"]
```

*One clone, never a second one; each team's chats share that team's folder and branch.*

## Which team this request creates

1. No team in this project yet: create team 1 in the clone folder as [Create team](SKILL.md) describes. It has no number, no worktree and no new branch.
2. Team 1 exists and its roster is complete: create the next team. Do not reuse team 1's chats for it.
3. The last team's roster is incomplete: say which roles are missing and ask once whether to complete that team or to create the next one.

Both kinds of team, project and admin, share one sequence of numbers.

## Create the worktree and branch

1. From the calling chat's folder run the [team worktree script](team_worktree.md) without `--create` and read its plan. Pass `--seen N` for each team number found in a lead chat's title but not in the plan's teams.
2. Tell the user the number, branch, folder and base revision, and list the files under "not carried": uncommitted work in the calling folder that the new team will not have.
3. Run the script with `--create`. Stop on `BLOCKED` and report it; never create the worktree by another route.
4. Offer once to copy the not-carried files into the new folder. Copy only on the user's yes, compare the copies, and say that the files now exist in two places. Never move, stash, commit or discard them.

The request that creates the team authorizes this worktree and local branch. It authorizes no commit, push, branch deletion or worktree removal.

## Who starts the chats

Start every chat of the team with the team's worktree as its working folder, and name that folder as the project root in each initial prompt.
Do not start a chat in the clone and move it afterwards: on 20 November 2026 a chat moved that way kept showing its old branch in the Claude phone app.
Where the surface cannot start a chat in a chosen folder, say so, keep the created worktree, and give the user the folder path to open by hand.

In Codex the calling chat creates the team's chats as [missing-chat creation](create-chats.md) describes.
In Claude a chat is listed under the chat that started it, and archiving a chat archives those under it. So the new team stays nested under the calling chat as one unit, and the team's own lead starts its twelve members:

```mermaid
flowchart LR
    L1["Calling chat<br/>team 1 lead"] -- "starts" --> L2["Team 2 lead<br/>in team 2's folder"]
    L2 -- "starts, on the user's first message" --> S["01–12 of team 2<br/>listed under team 2 lead"]
```

*The calling chat starts the new team's lead; that lead starts its twelve members, all nested beneath it.*

1. The calling chat starts only the new team's lead, in the new worktree: role 00 Governance with the [team lead title](../asdg-focus/rename-chat.md#team-lead-title), or the one ASDG Admin chat of an admin team. It does not detach the lead.
2. The lead's initial prompt only activates it and waits. It does not start the twelve members, because the desktop app does not let a chat start chats during a turn that another chat's message began.
3. When the user asks for Create team in the new lead, the lead adds 01–12 in its own folder, each listed beneath it, as [missing-chat creation](create-chats.md#in-claude) describes. Any other message creates no chat.
4. The calling chat reports the new lead's title and tells the user to ask for Create team there. The lead reports its twelve as created or pending, with any start the app refused.

Archiving the lead archives its team. That is intended: a team is one unit in the sidebar.

## Number in titles and receipts

Each chat of team N records the team number, worktree path and branch with its project binding in its receipt.
The number appears in the title as the [title contract](../asdg-focus/rename-chat.md#compose-the-title) says, for example `Alice ASDG Team Lead 2` and `05 Architecture 2`. Team 1 keeps its titles.
Routing still verifies project folder, role and stable thread ID; a number in a title proves no membership.

## What stays the same

Each team has its own lead under 00 Governance, or under ASDG Admin for an admin team. A team number grants no role and no authority.
Sprint state is a file in each team's folder, so two teams can show different sprint state until their branches are merged; merging is the human's decision.
Creating a team starts no project work and no sprint. The worktree script and team 2's folders worked in the Claude desktop app on 25 November 2026; on 25 November 2026 a sidebar test showed twelve sessions started by one chat nested beneath it. A lead starting its own twelve members is not yet observed end to end.
