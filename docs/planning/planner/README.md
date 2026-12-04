# The workshop's planning home

`plan.json` here is the workshop's structured Product Backlog, read by the [ASFG2-07 Planner](../../../asdg2/planner/README.md). Each item links its story file in [`docs/planning/`](../), whose wording stays the authority; the plan records order, status, priority and, once a sprint is planned, criteria, owners and evidence.

What it holds today:

- The story files as proposed items, each priority copied as written. The order follows those priorities and is marked as a proposal until Pablo decides it.
- [`planner-state-machine.md`](../planner-state-machine.md) as a reference, not a story.
- A Definition of Done drawn from the root [maintainer instructions](../../../AGENTS.md#how-to-work), marked proposed.
- Every file in `docs/planning/` as an item or a reference, plus the open certification-assessment task.
- The GitHub target Pablo chose: Issues in [`Elustondo-ai/asdg2`](https://github.com/Elustondo-ai/asdg2/issues) and the [asdg2 workshop plan](https://github.com/orgs/Elustondo-ai/projects/4) Project. `sync-state.json` records each issue and the last verified sync; run `/asdg2-project-plan-sync` to preview changes.
- No Product Goal and no sprint yet: each needs Pablo's decision.

Ask for the Planner's view with `python3 asdg2/planner/cli.py status`. Change this plan through the Planner's commands, not by hand; when the Planner runs a sprint it adds `runtime.json`, `receipts/`, `review/` and `sync-state.json` here.
