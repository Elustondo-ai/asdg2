# Scrum standard for ASFG2-07

**Status** Proposed by ASFG2-07 for Pablo's review. It answers acceptance criterion 2 of the [Planner story](../../docs/planning/planner-scrum-enforcement.md) for the workshop Planner. Source: the [official Scrum Guide](https://scrumguides.org/scrum-guide.html), 2020 edition, paraphrased.

Each Scrum element below is split three ways: what the software checks, what the team must inspect, and what ASFG adds as its own policy. Passing a software check is evidence for the team's inspection, never a substitute for it.

## Commitments and artifacts

| Scrum element | Software checks | Team inspects | ASFG policy |
| --- | --- | --- | --- |
| Product Backlog and Product Goal | Every story file is in `plan.json` or listed as a reference; a missing Product Goal is flagged | Order, value and whether the goal is right | Order and priority wording are the human's decisions; Planner orders are proposals |
| Sprint Backlog and Sprint Goal | A goal exists; each item has criteria, an owner and paths | Whether the selection serves the goal (`GOAL_UNLINKED` is judgment) | Writes need a named work item inside its paths |
| Increment and Definition of Done | Each item's criteria pass with specialist-owned evidence; DoD evidence is linked; hosted checks point to a live version | Whether the evidence actually shows the behavior | Done on GitHub only when the gate passes; the Planner never supplies evidence |

## Events

| Event | Software checks | Team inspects | ASFG policy |
| --- | --- | --- | --- |
| Sprint Planning | Readiness gate (draft→ready) and the pre-code artifacts | Forecast and plan | Human approval of the exact scope revision; clean sprint branch before start |
| Daily Scrum | `status`: blockers, missing evidence, next action and owner | Progress toward the goal and adaptation | Findings name who can act |
| Sprint Review | `review` saves the review page with each criterion as pass, fail or unverified | The Increment with stakeholders | One review page per sprint, kept current to closure |
| Sprint Retrospective | Nothing; ASFG2-07 brings the receipt, transition log and recurring findings | How to improve | Each chosen improvement becomes a backlog item with an owner |
| The Sprint and its end | Completed closure only from Ready to close; receipts are idempotent | Whether to accept or carry work forward | Closure, cancellation and carry-forward are the sprint owner's decisions, with a receipt |

## Accountabilities

Pablo acts as Product Owner, ASFG2-07 as Scrum Master and the specialists as Developers. The [Scrum guidance](scrum-guidance.md) says how each event is facilitated, how impediments are tracked and who decides what. No formal certification is claimed: that needs a named scheme, assessor, scope and assessment evidence, and stays a separate open item.
