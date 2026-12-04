# End-to-end tests through the Planner's entry point

[Source: test_planner_cli.py](test_planner_cli.py) runs [cli.py](../planner/cli.md) as a separate process, as the skill and a person would. Each test copies the [Sprint 006 fixture](fixtures/sprint-006/README.md) into a temporary Git repository on branch `sprint-007`.

| Case | What is asserted |
| --- | --- |
| Sprint 006 walkthrough | Advice in active names the blocked dependency and the review page as next step. After `review`, the next action is AC15's hosted checks, owned by 10 Review and Release, and deploying release 2 is listed. A completed close exits 3 with the plan unchanged. An unfinished close crashes after its receipt (exit 4); the retry carries the work forward; a repeat reports it already closed; one receipt exists. Sync preview reports planning-file coverage; apply without `--approved-by` exits 2; the approved apply converges, the carried-forward note reaches the issue body, and `links` lists the suggested views and six issues |
| Entry points agree | The CLI's start refusal has the same codes as the API's. `check-write` and the hook both refuse a write without a work item, and both allow it for S006-FIX. An untracked file makes start fail its preflight. `--github live` without a target explains how to record one; `sync-target` rejects a malformed URL, records a target and refuses to change it without `--replace` |
| Changing the target | `sync-target --replace` sets the old sync state aside in `previous_targets`; a preview against the new target creates every issue with no false missing-issue conflicts |
| Workshop backlog | `status` on the real `docs/planning/planner/` succeeds, names the next decision for Pablo and changes no file |
| Skill and registrations | The planner skill names the entry point, its commands and the sync skill; the sync skill names target, preview, approval, apply, resume and abandon and starts only when a person asks; the contract links the planner guide; the Claude Code and Codex registrations point to the contract |

Run `python3 -B -m unittest discover -s asdg2/tests -p test_planner_cli.py` from the repository root; it takes about two seconds.
These tests run the commands an agent would run. They do not start Claude Code or Codex, so they do not show that an agent follows the skill.
