# Tests for the Planner lifecycle

[Source: test_planner_lifecycle.py](test_planner_lifecycle.py) exercises [lifecycle.py](../planner/lifecycle.md), [engine.py](../planner/engine.md) and [advice.py](../planner/advice.md). Each test runs on a fresh copy of the [Sprint 006 fixture](fixtures/sprint-006/README.md) with the clock pinned.

| Case | What is asserted |
| --- | --- |
| Premature start of draft sprint 007 | Refused with wrong state, missing goal and items, no approval and a running sprint; no file changes |
| Start of a Ready sprint | Needs a human approval of the current scope revision; an agent cannot approve; a scope change makes the approval stale; a dirty tree, wrong branch or missing preflight each refuse; none of the refusals changes a file; then start writes the runtime |
| Writes | No work item, wrong path, open dependency, item not in the sprint, item already done, sprint in review or no sprint: each refused with its own code; resume needs a reason |
| Completed close in review | Refused, naming the pending hosted checks for AC15–AC19 and the done item that fails its DoD; state and files unchanged |
| Unfinished close | An agent or a missing statement is refused; Pablo's close saves a receipt with open criteria and carry-forward owners, verifies the stop, returns items to the backlog |
| Interrupted close | Crash after the receipt leaves the runtime active; a different outcome is refused; the retry completes the same receipt; a repeat returns it; one receipt exists |
| Full evidence | Ready to close and completed closure succeed; Planner-owned evidence is refused; lost verification reopens the sprint |
| Advice | Phase, goal and next action with its owner; deployment steps owned by Pablo; the blocked dependency and unrelated task are team judgment; the DoD failure prevents ready to close |
| Workshop backlog | Read from `docs/planning/planner/plan.json`: every source exists; the priority wording and the missing Product Goal are reported |

Run `python3 -B -m unittest discover -s asdg2/tests -p test_planner_lifecycle.py` from the repository root.
