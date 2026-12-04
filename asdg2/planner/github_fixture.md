# Simulated GitHub

[Source: github_fixture.py](github_fixture.py) is a GitHub Project and its Issues kept in one JSON file. It gives [github_sync.py](github_sync.md) the same calls a live adapter would offer, with no network. It saves after every call, so a sync interrupted in one process can be resumed by another.

| Collaborator | What it supplies or receives |
| --- | --- |
| [github_sync.py](github_sync.md) | Calls `snapshot` and the write methods; receives `GitHubUnavailable` and `GitHubWriteFailed` |
| [cli.py](cli.md) | Opens it for `sync --github fixture:PATH` |
| The sync and CLI tests | Create boards with `new_board`, edit them with `external_edit`, set faults with `configure` |

## Interface

- `new_board(repository, project_url, project=True)` returns an empty board; with `project=False` the sync must create the Project.
- `FixtureGitHub(path)` offers `identity`, `snapshot`, `create_project`, `create_field`, `create_issue` (returning the number and URL), `add_item`, `update_issue` and `set_field`, the same calls as [the live adapter](github_live.md).
- `external_edit(number, key, value)` stands in for a person editing the board: a capitalized key is a Project field, otherwise an issue attribute.
- `configure(available=False)` makes every call raise `GitHubUnavailable`. `configure(faults=[...])` sets the fault plan.

## Fault plan

Each fault names an `op`, how many matching calls to `skip`, how many `times` it fires, and a `mode`. `before` rejects the write. `after` applies the write and then loses the reply, the case where only a read-back can tell what happened. Every call is appended to `calls`, so tests can count retries.

## Limits

It models only what the Planner uses. It does not model GitHub's permissions, rate limits, eventual consistency or Project views.
