# Live GitHub adapter

[Source: github_live.py](github_live.py) connects [github_sync.py](github_sync.md) to a real GitHub repository and Project. It offers the same calls as [the fixture](github_fixture.md), so preview, apply, readback and resume run the same code live and in tests.

| Collaborator | What it supplies or receives |
| --- | --- |
| The product's `asdg/scripts/lib/cli_plan_github.py` | `GitHub`: credentials, bounded HTTPS without redirects, GraphQL error handling, pagination, Project lookup by number; imported, never changed |
| [github_sync.py](github_sync.md) | Calls `snapshot`, `identity` and the writes; receives `GitHubUnavailable` for failed reads and `GitHubWriteFailed` for failed or uncertain writes |
| [cli.py](cli.md) | Builds it from the target recorded in `plan.json` for `sync --github live` |

## Interface

- `parse_target(repository, project_url)` accepts `OWNER/REPO` and a Project URL under `/orgs/` or `/users/`, with or without a `/views/N` suffix.
- `LiveGitHub(repository, project_url)` uses `GH_TOKEN`, `GITHUB_TOKEN` or `gh auth token`. The token needs the `repo` and `project` scopes.
- `snapshot()` reads the repository, the Project, the Planner's fields, every issue with its Project membership and field values, and the Project's saved views.
- `create_field`, `create_issue`, `add_item`, `update_issue` and `set_field` each make one write. `create_project` always refuses: the Planner syncs only to a Project a person designated.

## Project fields

| Field | Type | Shows |
| --- | --- | --- |
| Plan Status | Single select: Backlog, Planned, Ready, In progress, In review, Blocked, Done | The Planner's derived status; Done only through the evidence gate |
| Backlog Order | Number | The backlog order, so a view can sort by it |
| Plan Priority, Plan Sprint, Sprint Goal, Plan Owner, Item Type, Parent Item, Blocked By, Acceptance Evidence | Text | Priority as written, iteration and goal, owner, epic/story/task relation, dependency reason, evidence links |

Missing fields are planned as creates in the preview. The built-in Status and other fields are left alone. A field with a Planner name but the wrong type, or a Plan Status without the options above, makes the snapshot fail with an explanation before any write.

## Effects and failures

Reads cost about seven API calls per snapshot; one apply reads at the start and once more to verify. GitHub's issue list can briefly omit a just-created issue, so the snapshot fetches any issue created by the same adapter that the list does not yet show. Archived Project items count as not visible. Issue bodies, closures and field values are written as planned; nothing is deleted. Tests are in [the live integration test](../tests/test_planner_github_live.md).
