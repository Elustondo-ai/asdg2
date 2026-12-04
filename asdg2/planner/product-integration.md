# Integrating the Planner's sync into the product

**Status** Notes for a later, separate decision. Nothing here has been promoted into `asdg/`.

The workshop sync was built on the product's [Project Plan Sync](../../asdg/07-planning/skills/project-plan-sync/SKILL.md) and verified against a live GitHub Project. Promotion would fold the verified parts into `asdg-project-plan-sync` rather than ship a second sync.

## What the workshop adds to the product's design

| Topic | Product today | Workshop Planner |
| --- | --- | --- |
| Transport | `cli_plan_github.GitHub` | Reused unchanged through [github_live.py](github_live.md) |
| Fields | Status, ASDG Priority, ASDG Team, ASDG Sprint | Ten Planner fields, including a number field for order and text fields for parent, blockers and evidence |
| Status | Synchronized like other fields | Derived; a board move to Done is accepted only through the evidence gate |
| Board edits | Field conflicts stop the sync | Same, plus human decisions on priority, order and owner are adopted into the plan |
| Approval | The explicit sync request authorizes ordinary writes | Each apply needs the token of the reviewed preview and `--approved-by` naming the human |
| Recovery | Journal with resume and abandon | Journal bound to the plan revision and digest and to the exact repository and Project; resume stops before replay if any changed |
| Success | Readback then publication of the cache | Success only with a clean readback and a second preview of zero operations and zero conflicts; only then does the last verified sync advance |
| Marker | `<!-- asdg-plan:ID -->` as the final paragraph | `<!-- asfg2-planner:ID -->` at the top, so workshop issues never collide with client ones |

## Suggested steps

1. Agree with Pablo which rows above become product policy, and record that decision first.
2. Move `github_live.py`'s field reading and writing into `cli_plan_github.py` behind a field map, keeping the product's field names for existing clients.
3. Port the binding, approval and success rules into `cli_plan_sync.py`, with the regression tests from [the sync tests](../tests/test_planner_sync.md) adapted to the product's cache.
4. Run the [live integration test](../tests/test_planner_github_live.md) against a client sandbox and Project, then update the product skill and its acceptance tests.

## Not carried over

The Sprint 006 fixture, the workshop backlog and the `asdg2-` skills stay in the workshop. The marker difference needs a migration decision before any client that already uses `asdg-plan` markers changes.
