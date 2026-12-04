# Sprint 006 fixture

A planning home for the Planner tests: `plan.json` and `runtime.json`, copied into a temporary folder before each test. Nothing here is changed by a test run.

It follows the [Sprint 006 acceptance example](../../../../docs/planning/planner-state-machine.md#acceptance-example--lifebuckets-sprint-006): release 1 live, the tested screen fixes awaiting deployment, AC14 passing for the release it verified, AC15 pending its remaining hosted checks, AC16–AC18 pending release 2 and hosted review, and AC19 pending a later release and a reload check. The sprint starts Active, so the Planner's first step is to save the review page.

Three additions demonstrate the story's advice cases: S006-RELOAD is blocked by S006-FIX; S006-X does not serve the Sprint Goal; S006-REL1 is marked done but lacks its documentation evidence. Sprint 007 is an empty draft for premature-start tests.

The criterion wording paraphrases the acceptance example. Links, revisions, owners and S006-X are invented test data under `example.invalid`, not LifeBuckets records, and the LifeBuckets repository was only read.
