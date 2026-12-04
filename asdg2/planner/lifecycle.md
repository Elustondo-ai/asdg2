# Sprint lifecycle and gates

[Source: lifecycle.py](lifecycle.py) holds the states, the allowed transitions and every check the Planner applies. It is pure: it reads a plan and the facts a caller passes in, and returns findings. It writes nothing, so a refusal cannot change state.

| Collaborator | What it supplies or receives |
| --- | --- |
| `plan.json` content | Items, sprints, Definition of Done, sprint owner and humans |
| [engine.py](engine.md) | Calls `check` before every transition |
| [advice.py](advice.md) | Calls `check` and `readiness` to explain the next step |
| [github_sync.py](github_sync.md) | Calls `item_done_findings` before accepting Done from the board |
| [cli.py](cli.md) | Calls `check_write` for `check-write` and the hook |

## Interface

- `check(plan, sprint_id, event, request, context)` returns `allowed`, `from`, `to`, `findings` and the `scope_revision`. Events are `ready`, `invalidate`, `start`, `review`, `resume`, `ready-to-close`, `reopen` and `close:completed|unfinished|cancelled`.
- `check_write(plan, runtime, path, item_id)` answers whether a path may change now for that work item.
- `item_done_findings`, `completion_findings` and `readiness` return the findings behind those answers.
- `scope_revision` digests what the human approves; any change to goal, branch, items, criteria, owners, paths, checklist or DoD makes an approval stale.
- `current_sprint` picks the running sprint, then a Ready one, then a draft.

## Findings

Each finding has a `code`, `message`, `action`, `owner` and `blocks`. `blocks` names the transition it prevents; `None` marks a matter for team judgment.

| Prevents a transition | Calls for team judgment |
| --- | --- |
| `GOAL_MISSING`, `NO_ITEMS`, `ITEM_NO_CRITERIA`, `ITEM_NO_OWNER`, `ITEM_NO_PATHS`, `DEPENDENCY_UNKNOWN`, `ARTIFACT_MISSING`, `DOD_UNDEFINED` | `GOAL_UNLINKED`: an item does not say how it serves the Sprint Goal |
| `APPROVAL_MISSING`, `APPROVAL_STALE`, `AUTHORIZATION_*`, `STATEMENT_MISSING`, `PREFLIGHT_*`, `RUNTIME_BUSY` | `DEPENDENCY_OPEN` at sprint level; it does block writes and Done for that item |
| `HOSTED_CHECK_PENDING`, `CRITERION_NOT_PASS`, `EVIDENCE_MISSING`, `EVIDENCE_OWNER`, `HOSTED_EVIDENCE_STALE`, `HUMAN_ACCEPTANCE_MISSING`, `DOD_FAIL` | `DOD_FAIL` on an item marked done, while the sprint is still running |
| `WRONG_STATE`, `REASON_MISSING`, `CARRY_FORWARD_OWNER_MISSING`, the write codes `NO_ACTIVE_SPRINT` to `PATH_OUT_OF_SCOPE` | |

## Limits

The CLI cannot authenticate a human: `actor` must be one of the plan's `humans`, and the name is recorded as given. Evidence is checked for presence, owner, and currency against a live deployment. Its quality is for the team to inspect.
Tests are described in [the lifecycle test companion](../tests/test_planner_lifecycle.md).
