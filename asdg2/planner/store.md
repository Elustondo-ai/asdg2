# Planning home store

[Source: store.py](store.py) reads and writes the files of one planning home. Every write is atomic, through a temporary file and a rename, and the plan is saved with compare-and-swap on its revision.

| Collaborator | What it supplies or receives |
| --- | --- |
| [engine.py](engine.md) and [github_sync.py](github_sync.md) | Use `lock`, `load_plan`, `save_plan`, `load_runtime`, `save_runtime` and the JSON helpers |
| [lifecycle.py](lifecycle.md) | Supplies the valid sprint states for validation |

## The home's files

| File | Holds |
| --- | --- |
| `plan.json` | Project, Definition of Done, backlog items, sprints with approvals, transitions and closure |
| `runtime.json` | Whether a sprint runs, which, and each authorized item's paths: the facts a write check needs |
| `receipts/sprint-ID-closeout.json` | One closeout receipt per sprint, completed with the runtime readback |
| `review/sprint-ID.md` | The sprint review page |
| `sync-state.json` | GitHub identities, bases, journal and last successful sync |

## Interface

- `Home(path)` refuses a folder without `plan.json`.
- `save_plan(plan, expected_revision)` writes only if the stored revision still equals the one read, then increments it.
- `save_runtime(value)` returns the value read back from disk, which callers verify.
- `lock()` holds an exclusive, non-blocking lock; a second command fails with a clear message instead of waiting.
- `now()` returns UTC time; `ASFG2_PLANNER_NOW` pins it for reproducible receipts and tests.

## Effects and failures

Invalid JSON, a missing key, duplicate ids or an unknown state raise `PlannerError`. Locking uses `fcntl`, so the store runs on macOS and Linux, not Windows.
