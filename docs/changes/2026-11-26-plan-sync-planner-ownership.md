# Planning owns Project Plan Sync

Pablo decided on 2026-11-26 that ASDG-07 Planning owns Project Plan Sync, that `/asdg-project-plan-sync` stays discoverable across the project, and that every role may read the plan directly.
The old `asdg` repository's `project-plan-sync` branch holds the same skill and engine at the shared location, so it supplied no further ownership change; its next-steps report keeps engine work separate.

## What changed

- The one canonical skill moved to `asdg/07-planning/skills/project-plan-sync/SKILL.md`. The Codex and Claude adapters still come from `templates/.agents/skills/asdg-project-plan-sync/`, which now points there.
- The cache-write exception in `cli_ownership.py` now allows only ASDG-07. Other roles, including the coordinator, are refused.
- [Plan roles](../../asdg/00-governance/docs/plan-roles.md) says every role reads the plan with no handoff, naming the source and how current it is. A sync request from another role returns OUT_OF_SCOPE to the coordinator, which routes it to 07.
- Links, the package list, 07's entry, README and acceptance cases follow. Two tests that assumed every public skill lives in `asdg/skills/` now allow this one role-owned skill.

## Checked

- The write restriction is proved by `asdg/tests/test_plan_sync.py`, `PlanSyncTests.test_cache_utility_exception_is_exact_and_belongs_to_planning`: allowed for ASDG-07 at the exact cache path; refused for ASDG-05, 08, 09, the coordinator and an unknown role, for a neighbouring planning file by a non-owner, and for `.asdg/sprint.json`.
- Plan sync tests (24), portable and distribution tests (69): pass. The portable test installs for both clients and confirms Codex and Claude adapters resolve to the same 07 file.
- Integrity check passes after the manifest refresh; full-suite result is in the report to Pablo.

## Not done or not verified

- A fresh Claude Code and Codex session has not been run: 08 answering a schedule question directly, and a sync request reaching 07 through the coordinator.
- Reviewer follow-up not started: route GitHub edits to acceptance criteria back to the content owner.
- Open question: whether the agent catalogue, which lists one skill per role, should also list this skill; adapters already handle discovery.
- Not touched: sync behavior, field history, backlog mapping, performance, the live GitHub pilot, and the agent catalogue's single skill entry for 07.
- Nothing is committed or pushed.
