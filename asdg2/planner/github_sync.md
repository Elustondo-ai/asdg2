# GitHub Issues and Project sync

[Source: github_sync.py](github_sync.py) shows every backlog item as one GitHub issue in a Project. It reconciles edits made on the board without losing either side's decisions, building on the product's Project Plan Sync rules. The same code runs against [the live adapter](github_live.md) and [the fixture](github_fixture.md).

| Collaborator | What it supplies or receives |
| --- | --- |
| `plan.json` via [store.py](store.md) | The desired records and the recorded target; adopted board decisions come back as `board_changes` |
| `sync-state.json` | Each item's issue number, URL and verified base; the journal; history; the last verified sync |
| [lifecycle.py](lifecycle.md) | `item_done_findings`: the evidence gate for Done |
| An API object | `identity`, `snapshot` and one method per write |

## What GitHub shows

Each issue body starts with the marker `<!-- asfg2-planner:ID -->`; identity never comes from a title. The body links the source file and acceptance criteria in the plan's repository (`project.source_ref`, default `main`), and shows the parent, blockers, notes, carry-forward and each criterion's evidence. The Project fields are listed in [github_live.md](github_live.md). Status is derived: Done only when the evidence gate passes, Blocked while a dependency is open, otherwise the sprint's phase or Backlog.

## Preview

`run_preview` reads GitHub once and writes nothing. It returns the target repository and Project, the operations (field and issue creates, Project membership, updates with before and after), adoptions, conflicts, the planning files missing from the plan, marked issues outside the plan, and a token. The token pins the plan, the verified bases, the board, the target and the resolutions. Saved views are not pinned.

| Field changed since the last verified sync | Result |
| --- | --- |
| Only in the plan | Pushed to GitHub |
| Only on GitHub: Priority, Order or Owner | Adopted into the plan as a human decision |
| Only on GitHub: Status to Done | Adopted if the evidence gate passes; otherwise a `done_without_evidence` conflict, resolvable only with `local` |
| Only on GitHub: title, or any derived field | `board_edit` conflict; a title may be settled either way, a derived field only with `local` |
| On both sides, or never verified | `concurrent_edit` or `unbased` conflict |

## Apply, resume and abandon

- `apply(home, api, token, resolutions, approved_by)` needs the preview's token and a human from the plan's `humans`. Any unresolved conflict refuses the whole apply; nothing is written and the last verified sync stays as it was.
- The journal records the operations, the approval, the plan revision and digest, and the exact repository and Project. Operations run one at a time from one fresh read, so a write whose reply was lost is found again rather than repeated.
- `resume` first compares the plan and the target with the journal. If either changed it stops with `stale` before any write, and explains how to abandon and preview again. `abandon` sets the journal aside in history; markers keep a fresh preview from duplicating issues.
- `verify_only` (`sync --verify`) reads GitHub back without writing. It records the bases and the last verified sync only when the board already matches the plan exactly, so it needs no approval. Changing the target with `sync-target --replace` moves the old target's bases to `previous_targets`.

## Success means verified

After the last write, the run reads GitHub back. It checks for exactly one issue per planned item, membership in the Project, and every value as planned, then runs a second preview. Only a clean readback and a second preview with zero operations and zero conflicts gives `complete` and `converged`, and advances the last verified sync. A value that does not read back keeps its old base, so the next preview shows it again. `links` returns the Project, its saved views, suggested views and every issue.

## Limits

GitHub's native sub-issues and issue dependencies are not used; parent and blockers are fields and body text. An edit made on GitHub during the few seconds of an apply is caught by the readback, not before its write. Tests are in [the sync tests](../tests/test_planner_sync.md) and [the live test](../tests/test_planner_github_live.md).
