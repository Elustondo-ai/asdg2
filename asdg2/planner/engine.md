# Planner engine

[Source: engine.py](engine.py) carries out Planner decisions. Each command takes the home's lock, asks [lifecycle.py](lifecycle.md) for a decision, and writes only when it is allowed. A refusal returns the decision and leaves every file as it was.

| Collaborator | What it supplies or receives |
| --- | --- |
| [store.py](store.md) | Lock, plan with compare-and-swap revision, runtime state, receipts |
| [lifecycle.py](lifecycle.md) | The decision and findings for each request |
| [review_page.py](review_page.md) | The review page, refreshed on every transition from start onward |

## Interface

- `transition(home, sprint_id, event, request, preflight, fault=None)` requests one transition. `request` carries `actor`, `statement`, `reason`, `revision`, `outcome` and `carry_forward`. It returns `status` of `done`, `refused`, `closed` or `already_closed`.
- `approve(home, sprint_id, actor, statement)` records a human approval of the current scope revision. It needs a Ready plan and a name from the plan's humans.
- `record_evidence(home, item, criterion, status, owner, link, ...)` lets a specialist record evidence it owns. The Planner cannot be the owner. A non-pass result on a Ready-to-close sprint reopens it to In review.

## What each transition writes

| Event | Writes |
| --- | --- |
| `start` | `runtime.json` with the sprint and each item's paths, verified by readback; items move to in progress; the provisional review page |
| `review` | The reviewed revision, the criterion assessment and the review page |
| every transition | One entry in the sprint's `transitions` log: event, from, to, actor, time, reason and evidence |

## Close, crash and retry

Closing saves the receipt under `receipts/` and marks the sprint `closing` before it stops the runtime. It then reads the runtime back and records the terminal state. Unfinished items return to the backlog with `carried_from` and their carry-forward owner.
If the command stops after the receipt, running it again reads the runtime first and completes the same receipt. A close of an already closed sprint returns the existing receipt and writes nothing. `ASFG2_PLANNER_FAULT=after-receipt`, or `fault=`, simulates that crash in tests.

## Effects and failures

It writes only inside the home folder. A changed plan revision, a held lock or an unverified runtime readback stops the command with `PlannerError`, and nothing further is written. Tests are in [the lifecycle test companion](../tests/test_planner_lifecycle.md) and [the CLI test companion](../tests/test_planner_cli.md).
