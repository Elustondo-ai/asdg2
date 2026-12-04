---
name: asdg2-planner
description: Invoke the ASFG2-07 workshop planner for backlog and sprint status, gated Scrum transitions, write checks and GitHub Project sync in the asdg2 repository.
disable-model-invocation: true
---

# ASFG2 Planner

Read [the ASFG2-07 agent contract](../../agents/asfg2-planner.md) and follow it in the workshop repository. Use the caller's requested planning scope. When a native agent is available and delegation is authorized, use the ASFG2 Planner registration. Otherwise apply the same contract in the current chat.

## Run every procedure through the Planner's entry point

From the repository root, run `python3 asdg2/planner/cli.py`; [its guide](../../planner/README.md) explains each command. The default home is the workshop backlog in `docs/planning/planner/`; `--home DIR` selects another plan, such as a test fixture. Never edit `plan.json`, `runtime.json`, receipts or `sync-state.json` by hand: a hand edit skips the gates.

| To | Command |
| --- | --- |
| Explain the goal, phase, blockers and next action | `status` (or `status --sprint ID`) |
| Show the ordered backlog and planning-folder gaps | `backlog` |
| Record readiness, review or ready to close | `transition ready`, `transition review`, `transition ready-to-close` with `--sprint ID` |
| Record a human approval or start | `approve --sprint ID --actor NAME`, then `transition start --sprint ID --actor NAME` |
| Close a sprint | `transition close --sprint ID --outcome completed\|unfinished\|cancelled --actor NAME --statement "..."` |
| Record specialist evidence | `evidence --item ID --criterion ID --status pass --owner ROLE --link URL` |
| Check a write before making it | `check-write --path PATH --item ID` |
| Show the plan in a GitHub Project and its Issues | Use [`/asdg2-project-plan-sync`](../asdg2-project-plan-sync/SKILL.md); `links` lists the last synced links |

## Rules that keep the checks honest

- Report the Planner's advice and refusals as printed. Exit code 3 means a gate refused and nothing changed; give the remedy and its owner.
- Pass `--actor` only with the name of the human who made that decision in this conversation, and `--statement` in their words. Approving, starting, accepting and closing are never your decision.
- Evidence belongs to the specialist who produced it; never record it under ASFG2-07.
- After an interruption (exit code 4), run the same close again. The Planner reads state back before any retry.
- GitHub writes happen only through `/asdg2-project-plan-sync`, after the human approves the exact preview.
- `hook` is a PreToolUse adapter for client projects. It is not installed here: no sprint gate applies to workshop maintenance.
