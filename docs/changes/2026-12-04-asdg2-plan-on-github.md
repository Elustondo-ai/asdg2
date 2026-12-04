# The workshop plan on GitHub, for real

Pablo asked for `/asdg2-project-plan-sync` to stop syncing to the test setup and put the workshop plan in the asdg2 project itself. That means its Issues in the public `Elustondo-ai/asdg2`, by design, and a GitHub Project of its own. He chose a new Project, closing the test copies, and a branch with a pull request for the Planner work. It follows the [live sync record](2026-12-02-asdg2-project-plan-sync.md).

## What was done on GitHub

- **Project:** created [asdg2 workshop plan](https://github.com/orgs/Elustondo-ai/projects/4), Project 4, linked to `Elustondo-ai/asdg2`, and recorded it as the plan's target.
- **Apply:** Pablo approved preview `8b2c085aba4f7a13`. The apply created the ten Planner fields and [issues #2–#8](https://github.com/Elustondo-ai/asdg2/issues), each in the Project with its fields.
- **Readback:** it reported `unverified`. GitHub's issue list did not yet show #8, created seconds earlier; the issue and its Project item already existed. The last verified sync stayed at "never", as the success rule requires.
- **Verify:** a fresh preview showed 0 operations and 0 conflicts. The new read-only `sync --verify` then recorded the sync as verified at 2026-12-04T18:29:14Z.
- **Test copies:** sandbox issues #13–#19 were closed and removed from test Project 3. Nothing was deleted.

## What changed in the workshop

- **Target switching:** `sync-target --replace` sets the old target's sync state aside in `previous_targets`. Without it, the sandbox issue numbers would have produced seven false "missing issue" conflicts.
- **List lag:** the live adapter fetches, through GitHub's own issue endpoint, any issue it created that the issue list does not yet show.
- **Verify:** `sync --github live --verify` records a readback only when GitHub already matches the plan exactly. The skill uses it after an unverified result whose fresh preview is clean.
- **Plan and docs:** `plan.json` and `sync-state.json` now record the real target and the verified issues. The skill, guides and test pages describe the three changes above.

## What was checked

- **Planner tests:** the 26 offline tests passed under Python 3.13, including new ones for target switching and read-only verify. The live integration test against `asdg2-sandbox` and test Project 3 passed in 173 seconds, including a new step that hides a fresh issue from GitHub's list.
- **Workshop checks:** integrity passed and registration is current. The workshop suite ran 38 tests with only the known macOS installer error and the live test skipped. The product suite ran 426 tests, 0 failed, 15 skipped, as before.

## Not done or not verified

- The issue bodies link to `docs/planning/` on `main`. Those links resolve once the pull request is merged.
- Board views still need saving by hand; GitHub's API cannot create them.
