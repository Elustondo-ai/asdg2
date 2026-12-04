# Planner command line

[Source: cli.py](cli.py) is the Planner's normal entry point. The [planner skill](../skills/asdg2-planner/SKILL.md) runs it, and so does a person. Each command routes to the same functions the tests call directly, so every entry point gives the same answer.

| Collaborator | What it supplies or receives |
| --- | --- |
| [advice.py](advice.md) | `status` and `backlog` reports |
| [engine.py](engine.md) | `transition`, `approve` and `evidence` |
| [lifecycle.py](lifecycle.md) | `check-write` and `hook` decisions |
| [github_sync.py](github_sync.md), [github_live.py](github_live.md) and [github_fixture.py](github_fixture.md) | `sync`, `sync-target` and `links` |
| Git, through `--repo` | Branch and clean-tree preflight for `start`; `HEAD` as the default reviewed revision; the folders checked for backlog coverage |

## Interface

`python3 asdg2/planner/cli.py [--home DIR] [--repo DIR] [--json] COMMAND`

| Command | Does |
| --- | --- |
| `status [--sprint ID]`, `backlog` | Prints the advice; changes nothing |
| `transition EVENT --sprint ID` | `ready`, `invalidate`, `start`, `review`, `resume`, `ready-to-close`, `reopen` or `close --outcome ...`, with `--actor`, `--statement`, `--reason`, `--revision`, `--carry ITEM=OWNER` |
| `approve --sprint ID --actor NAME` | Records a human approval of the current scope revision |
| `evidence --item --criterion --status --owner [--link]` | A specialist records evidence it owns |
| `check-write --path P [--item ID]` | Answers whether that write is authorized now |
| `hook [--item ID]` | Reads a Claude Code PreToolUse event on stdin; exit 2 with the reason on stderr denies the tool call. The work item comes from `--item` or `ASFG2_WORK_ITEM` |
| `sync-target --repository OWNER/REPO --project URL [--replace]` | Records the live target in `plan.json`; changing a recorded target needs `--replace` and sets the old target's sync state aside |
| `sync --github live` or `--github fixture:PATH` | Preview; add `--apply --plan TOKEN --approved-by NAME`, or use `--resume`, `--abandon`, `--verify` (read-only readback) or `--resolve ITEM:FIELD=local\|remote` |
| `links` | The Project, its views and each issue |

`--home` defaults to the workshop's `docs/planning/planner/`, and `--repo` to this repository. Preflight ignores changes inside the home folder, which the Planner writes itself.

## Exit codes and failures

`0` done or allowed; `2` the request could not be carried out (bad home, stale preview, missing approval, unresolved conflicts, no target, held lock); `3` a gate refused and nothing changed; `4` GitHub unavailable, interrupted, stale, unverified or changed during sync. The [`asdg2-project-plan-sync` skill](../skills/asdg2-project-plan-sync/SKILL.md) is the supported way to run the live sync.
The hook is provided and tested; it is not installed in the workshop, where no sprint gate applies. Tests are in [the CLI test companion](../tests/test_planner_cli.md).
