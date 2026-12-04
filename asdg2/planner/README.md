# The planner folder: ASFG2-07's engine for the workshop

This folder is the working Planner behind the [ASFG2-07 contract](../agents/asfg2-planner.md), the [`asdg2-planner` skill](../skills/asdg2-planner/SKILL.md) and the [`asdg2-project-plan-sync` skill](../skills/asdg2-project-plan-sync/SKILL.md). It reads a structured plan, explains where a sprint stands and enforces the [Planner state machine](../../docs/planning/planner-state-machine.md). It also shows the plan as GitHub Issues in a Project. It belongs to the workshop and is never shipped; promoting it into `asdg/` is a separate decision.

```mermaid
flowchart LR
    CLI["cli.py<br/>entry point and hook"] --> E["engine.py<br/>applies decisions"]
    CLI --> A["advice.py<br/>status and next action"]
    CLI --> G["github_sync.py<br/>Issues and Project"]
    E --> L["lifecycle.py<br/>the one set of gates"]
    A --> L
    G --> L
    E --> S["store.py<br/>plan, runtime, receipts"]
    G --> F["github_fixture.py<br/>simulated GitHub"]
    G --> H["github_live.py<br/>real GitHub, via the product transport"]
```

*Every entry point, including a move to Done on the GitHub board, reaches the same gates in `lifecycle.py`.*

## Where to start

| Open | To learn |
| --- | --- |
| [cli.md](cli.md) | The commands, exit codes and the PreToolUse hook adapter |
| [lifecycle.md](lifecycle.md) | States, transitions and every finding code, with what each blocks |
| [advice.md](advice.md) | How status picks recommendations and the next action |
| [engine.md](engine.md) | What a transition writes, and how close stays idempotent after a crash |
| [github_sync.md](github_sync.md) | Field-by-field reconciliation, conflicts, the journal and resume |
| [github_live.md](github_live.md) | The live adapter, its Project fields and what it never does |
| [github_fixture.md](github_fixture.md) | The simulated GitHub and its fault plan |
| [store.md](store.md) and [review_page.md](review_page.md) | The planning home's files and the review page |
| [scrum-standard.md](scrum-standard.md) and [scrum-guidance.md](scrum-guidance.md) | How Scrum maps to checks, inspection and policy; how ASFG2-07 facilitates each event and tracks impediments |
| [product-integration.md](product-integration.md) | How the verified sync could later fold into the product's `asdg-project-plan-sync` |

## Planning homes

A home is a folder holding `plan.json`. The workshop's is [`docs/planning/planner/`](../../docs/planning/planner/README.md); the tests copy the [Sprint 006 fixture](../tests/fixtures/sprint-006/README.md). The Planner adds `runtime.json`, `receipts/`, `review/` and `sync-state.json` as it works.

Run `python3 asdg2/planner/cli.py status` from the repository root. Python 3.9 or newer is enough; the tests were run with 3.13.
