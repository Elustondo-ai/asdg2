# Tests for the Planner's GitHub sync

[Source: test_planner_sync.py](test_planner_sync.py) exercises [github_sync.py](../planner/github_sync.md) against [the simulated GitHub](../planner/github_fixture.md). It starts from the [Sprint 006 fixture](fixtures/sprint-006/README.md) and a board without a Project. No network is used.

| Case | What is asserted |
| --- | --- |
| First sync | Creates the Project, fields and one marked issue per item; readback has no problems and a second preview has no operations. Blocked, parent and evidence fields are right; an item marked done that fails its DoD stays open. Links cover the Project, the suggested views and six issues |
| Board moves an item to Done without evidence | A `done_without_evidence` conflict naming AC16; `remote` cannot settle it; apply is refused with the board, the plan and the last verified sync unchanged; `local` restores the board and the second preview is clean |
| Board moves a fully evidenced item to Done | Adopted through the same gate; the plan records it as a board change and the issue closes |
| Human edits and concurrent edits | A priority change on the board is adopted; a title changed on both sides conflicts and holds back the whole apply; a plan-only owner change is pushed; resolving the title with `remote` adopts it |
| Regression: a conflict appears during apply | A teammate edits a field the interrupted sync already wrote; resume ends as `conflict`, not converged, and the last verified sync keeps its earlier time |
| Regression: plan or target changed while interrupted | Resume against another Project, then after a plan edit, stops as `stale` before any write and names `sync --abandon`; the journal is kept; after abandon a fresh sync converges |
| Approval | Apply without `approved_by`, or approved by ASFG2-07, is refused before any GitHub call |
| Read-only verify | With GitHub already matching, verify records the missing base and the last verified sync without a single write; with a pending change it records nothing |
| Interrupted sync | A lost reply after a create and a rejected add are both resumed; no duplicate issue is created and create is called exactly once per item |
| Board edited during an interruption | Resume stops without overwriting; after abandon, a fresh preview shows the conflict |
| Unavailable GitHub and stale previews | Preview and apply report the last successful sync; apply with an outdated token is refused |

Run `python3 -B -m unittest discover -s asdg2/tests -p test_planner_sync.py` from the repository root.
These tests show the reconciliation logic. They do not show that a live GitHub Project accepts the same calls.
