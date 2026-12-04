# ASFG2-07 Project Plan Sync against live GitHub

Pablo asked to finish ASFG2-07 so that he can type `/asdg2-project-plan-sync` in Claude Code and see the workshop plan in a real GitHub Project and its Issues. It builds on the [Planner engine record](2026-12-02-asfg2-planner-engine.md) and the [Planner story](../planning/planner-scrum-enforcement.md). He asked for testing directly against GitHub rather than an emulator. He chose a new dedicated test Project, and closing and removing the test issues afterwards.

## What changed

- [`github_live.py`](../../asdg2/planner/github_live.md) connects the sync to GitHub, reusing the product's `cli_plan_github` transport unchanged. It never creates a Project and never deletes anything.
- **Recovery defects fixed** in [`github_sync.py`](../../asdg2/planner/github_sync.md):
  - An unresolved conflict refuses the whole apply. Success, convergence and a new last-verified time all need a clean readback and a second preview of zero operations and zero conflicts.
  - The journal is bound to the plan revision and digest and to the exact repository and Project. Resume stops as `stale`, before any write, if either changed.
- **Sync rules.** Every apply needs the reviewed preview's token and a named human (`--approved-by`). The readback covers Project membership.
- **Preview.** It shows the exact target, grouped creates and updates, conflicts with their `--resolve` choices, planning files missing from the plan, and the apply command.
- **Commands and skill.** `sync-target` records the target in `plan.json`. The new [`asdg2-project-plan-sync`](../../asdg2/skills/asdg2-project-plan-sync/SKILL.md) skill was registered with `register_skills.py`.
- **Workshop plan.** [`plan.json`](../planning/planner/README.md) now accounts for every planning file: `asfg-common-and-governance` was added, blocked by the Planner story as its review point says. It also holds the open `scrum-certification-assessment` task and an empty target slot.
- **Guidance.** [Scrum guidance](../../asdg2/planner/scrum-guidance.md) covers the Scrum Master's facilitation, impediments and ownership. [Product integration notes](../../asdg2/planner/product-integration.md) describe a later promotion.

## What was checked

Run with Python 3.13.18 on macOS. The product suite ran 426 tests with 0 failures and 15 skipped, as before. The live integration test passed twice, in 186 and 178 seconds.
The workshop suite ran 36 tests on both 3.13 and 3.9.6. The only error is the known installer test (`.bashrc` versus `.bash_profile`); the live test is skipped without its target. Integrity passed and registration is current.
The new regression tests fail when either defect is reintroduced: converged meaning "no operations", the timestamp ignoring conflicts, apply despite conflicts, and resume ignoring the binding.

The live test ran against `Elustondo-ai/asdg2-sandbox` and [Project 3](https://github.com/orgs/Elustondo-ai/projects/3), which was created for it. It covered:

- **Preview and approval.** Preview showed the target; apply without approval was refused.
- **Apply.** The approved apply converged with a clean readback.
- **Board changes.** A Done without evidence was blocked; a priority change on the board was adopted.
- **Recovery.** A lost reply was resumed without a duplicate. Stale binding stopped with zero writes.
- **Clean-up.** Each run's issues were closed and removed from the Project.

A read-only live preview of the workshop plan against that target listed seven issues to create and no conflicts.

## Not done or not verified

- The first live apply of the workshop plan is left to Pablo. The skill has not been run by an agent in a fresh Claude Code session.
- Project views cannot be created through the API; the suggested views need saving by hand. Source links in issue bodies point to `main` and work once `docs/planning/` is pushed.
- Nothing changed under `asdg/`, so `record_change.py` was not run. Nothing is committed.
