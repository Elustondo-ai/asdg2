# One update for methodology files and adapters

Pablo asked to start the fix from the regression-test checkpoint, commit `7d10031`, following ChatGPT's design review: remove the expected-failure marker first, build one update path on the existing push-replace transaction, point the Update skill at it, prove a healthy and a stranded client, cover the two agreed local-edit cases, and stay in disposable clients.

## Before the fix

With the marker removed, the regression test failed where it was recorded to: `init --dry-run` refused with `Refusing to overwrite existing file: …/.claude/skills/asdg-help/SKILL.md`.

## What changed

- **A new `update` command** takes `push-replace`'s options and runs its preview, exact plan, backups, verification and recovery. Only the rule for a differing file changes; `push-replace` behaves as before.
- **For `asdg/`**, upgrade's own baseline and classifier decide: a file still at its baseline takes the package's bytes, a local-only edit is kept, and an edit on both sides is a conflict.
- **For adapters**, a file ASDG generated is refreshed. An edit whose upstream rendering is unchanged since the baseline is kept; anything else is a conflict: both changed, origin unknown, or edited and removed upstream.
- **Stranded legacy clients.** Without a receipt, the binding's manifest hash is looked up in the canonical source's history, and that package's adapters are rendered with the same renderer. This is what tells the stranded client's stale adapters from real edits.
- **The ownership receipt** gains an optional `accepted_local_sha256` for whole files. `verify`, the post-apply check and `push-replace --verify` accept a recorded edit.
- **Update plans also bind** the strategy, the target's HEAD, the kept paths and both baselines.
- **The Update skill** now drives `update`. Its adapter template, Help, the skill index, three operator pages and the four companions of the changed code were updated to match.

## What was checked

| Check | Result |
| --- | --- |
| Marker removed first | Failed at the recorded step with the recorded error |
| Five tests in `test_sync.py`: fixture, healthy update, stranded recovery, kept edits, conflict | Pass |
| Engine broken on purpose: no history rebuild | Stranded test fails: stale adapters were kept as local edits |
| Engine broken on purpose: `verify` ignores kept edits | Keep test fails: the update's own verification rolled the apply back |
| Real ZIPs in disposable clients, from a scratch clone of the workshop plus this diff | Healthy: 7 files changed. Stranded: `init` refused and `verify` failed first, then 4 changed with A's adapters rebuilt from its commit. Both: adapters hold B, `verify` passes, second preview plans nothing, `app.py` untouched |
| Push-replace, install, mod and build-identity suites | 103 run, none failed |
| Product suite | 419 run, none failed, 8 skipped, no expected failures; the three new tests account for the rise from 416 |
| Workshop suite | 7 run, none failed |
| Integrity after recording | Pass; 13 receipts appended, manifest refreshed |

## Not done or not verified

- **No real client was touched.** `asdg2-update-client` still uses `push-replace`; moving it to `update` is the next step.
- **The source must be a canonical Git checkout,** as for `push-replace`; a ZIP cannot be an update source yet. A checkout missing the client's original commit, such as a shallow clone, turns a stranded recovery into a "cannot tell" conflict. Checking a ZIP's contents against an independent build before running its code is not done.
- **`init` does not know about kept edits.** After an update that kept an adapter edit, an `init` refresh refuses rather than overwriting; it is not needed after an update.
- **Untested edge cases:** an edited adapter removed upstream, and a new managed path colliding with an existing project file. Both are now tested, with a fix for clients without a receipt; see [the edge cases](2026-11-28-update-edge-cases.md).
- **Clients without an `owner/repo` origin and a committed HEAD** still cannot be updated.
- This checkpoint is committed on the review branch `claude/bold-planck-tz14vw` only; it is not merged.
