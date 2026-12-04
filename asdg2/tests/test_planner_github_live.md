# Live integration test against GitHub

[Source: test_planner_github_live.py](test_planner_github_live.py) runs the Planner's sync against a real repository and Project through [the CLI](../planner/cli.md) and [the live adapter](../planner/github_live.md). It is skipped unless both variables name a test target:

```bash
ASFG2_LIVE_REPOSITORY=Elustondo-ai/asdg2-sandbox ASFG2_LIVE_PROJECT=https://github.com/orgs/Elustondo-ai/projects/3 python3 -B -m unittest discover -s asdg2/tests -p test_planner_github_live.py
```

It uses the [Sprint 006 fixture](fixtures/sprint-006/README.md), with each item id prefixed by a run id so that runs never meet. It takes about three minutes and needs a `gh` login with the `repo` and `project` scopes.

| Step | What is asserted on GitHub |
| --- | --- |
| Preview | The exact repository and Project, six issues to create, no conflicts |
| Apply without approval | Refused; no issue exists |
| Approved apply | Complete and converged; readback clean; second preview 0 and 0; six issue links. Each issue is in the Project with its status, blocker, order, parent and evidence; an item that fails its DoD stays open |
| Lagging issue list | With a just-created issue hidden from GitHub's list response, the snapshot still finds it through its own endpoint |
| Board moves an item to Done without evidence | Conflict; apply refused; last verified sync unchanged; `local` restores the status |
| Board priority change | Adopted into the plan |
| Write whose reply is lost | Resume reads it back; still six issues; converged |
| Target or plan changed while interrupted | Resume stops as `stale` with zero writes; after abandon, a new approved apply converges and the final preview is empty |
| Clean-up | Every issue of the run is removed from the Project and closed; nothing is deleted |

The Project keeps the ten Planner fields it gained. The test shows that the code works against GitHub's API; it does not show how a person reads the Project, which needs a look at the board.
