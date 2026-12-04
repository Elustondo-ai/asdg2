# ASFG2-07 Planner: a working engine for the workshop

Pablo asked for ASFG2-07 to become the workshop's first working specialist, built and tested in `asdg2/`. It delivers the [Planner Scrum enforcement story](../planning/planner-scrum-enforcement.md) for the workshop and follows the [Planner state machine](../planning/planner-state-machine.md). Promotion into `asdg/` is a later decision after his review. LifeBuckets was only read.

## What changed

- [`asdg2/planner/`](../../asdg2/planner/README.md): the lifecycle gates, an engine that applies them, advice, the review page, a store, a GitHub sync and a simulated GitHub. [`cli.py`](../../asdg2/planner/cli.md) is the one entry point, with a PreToolUse hook adapter that is not installed here. Each file has a companion.
- The [skill](../../asdg2/skills/asdg2-planner/SKILL.md) and [agent contract](../../asdg2/agents/asfg2-planner.md) now route Scrum procedures through that entry point; the adapters were regenerated. A proposed [Scrum standard](../../asdg2/planner/scrum-standard.md) maps the Scrum Guide to software checks, team inspection and ASFG policy.
- [`docs/planning/planner/plan.json`](../planning/planner/README.md) is the workshop's structured backlog: the proposed stories with their priority wording as written (a fifth was added by concurrent work during this change), the order marked as a proposal, no Product Goal, no sprint and no Project.
- Three test files and a [Sprint 006 fixture](../../asdg2/tests/fixtures/sprint-006/README.md) built from the acceptance example; its links and the unrelated task are invented test data.

## What was checked

Run with Python 3.13.18 on macOS. The product suite ran 426 tests with 0 failures and 15 skipped, matching the earlier records; nothing under `asdg/` was changed by this work.
The workshop suite ran 32 tests: the 20 new Planner tests passed and the one known installer error remained (`.bashrc` expected, `.bash_profile` used on macOS). Python 3.9.6 gave the same result. Integrity passed and skill registration is current.
Six deliberate breaks each made a Planner test fail. They were: a repeated close writing again, pending hosted checks ignored, board Done accepted without evidence, resume retrying without a read-back, a write without a work item, and start skipping preflight.

The Sprint 006 walkthrough through the CLI showed the following:

- **Advice.** In review, the next action is AC15's remaining hosted checks (owner 10 Review and Release), and deploying release 2 is Pablo's step.
- **Blocked close.** A completed close exits 3 with the state unchanged.
- **Unfinished close.** It crashes after its receipt; the retry carries four items forward and leaves one receipt.
- **GitHub sync.** It converges with a clean readback and second preview. A board move to Done without evidence becomes a visible conflict.

`record_change.py` was not run: no product document changed. The uncommitted `asdg/` edits in this worktree belong to other work and were left alone.

## Not done or not verified

- No live GitHub adapter exists and no test Project was used; the view filter URLs are unverified on GitHub.
- No agent session was started, so it is unverified that Claude Code or Codex follows the skill. The hook is untested inside Claude Code itself.
- The CLI records a human's name; it cannot authenticate the human. Sprint Retrospective and the Scrum accountabilities are not modeled.
- `docs/planning/asfg-common-and-governance.md` appeared during this work; the Planner reports it as not yet in the backlog.
- Reusable for ASFG later: `lifecycle.py`, `engine.py`, `advice.py`, `review_page.py`, the merge rules in `github_sync.py`, the fixture and the three test files. Each would need client paths, `.asfg/` runtime state and a live adapter.
