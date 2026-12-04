# Planner advice

[Source: advice.py](advice.py) turns the plan into the Planner's explanation. It shows the goal and phase, the selected work, blockers and missing evidence, then recommendations, human decisions and one next action. It writes nothing.

| Collaborator | What it supplies or receives |
| --- | --- |
| [lifecycle.py](lifecycle.md) | `check` for the natural next transition, `readiness` and `completion_findings` for judgment items |
| [cli.py](cli.md) | Passes runtime state, issue links from the last sync and planning-folder coverage |

## Interface

- `status(plan, sprint_id=None, runtime=None, issues=None, coverage=None)` returns the report as data. Without an open sprint it returns `backlog_status`.
- `render(report)` and `render_decision(decision)` produce the text the CLI prints.

## How the next action is chosen

The next transition follows the state: draft→ready, ready→start, active→review, in review→ready to close, ready to close→close completed. If a finding blocks it, the first blocking finding gives the action and its owner. Otherwise, start and completed closure go to the sprint owner as decisions. The Planner records ready, review and ready to close itself.
Every recommendation names the issue (the GitHub link once synced), the evidence, a concrete action, the owner and its effect: `prevents <transition>` or `team judgment`. For a running sprint the human decisions also offer unfinished closure, carrying named items forward.

## The backlog view

With no open sprint, the report lists the backlog in its recorded order with each story's priority wording, unchanged. It reports which `backlog_sources` were checked and which files there are not yet in the backlog. It flags a missing Product Goal and an order that is still a proposal.

## Limits

Advice uses the plan as recorded; it does not read Git or GitHub itself. Tests are in [the lifecycle test companion](../tests/test_planner_lifecycle.md) and [the CLI test companion](../tests/test_planner_cli.md).
