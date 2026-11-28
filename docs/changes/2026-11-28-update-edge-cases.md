# Update edge cases: second edits, removals and collisions

After the [single update path](2026-11-28-single-update-path.md) was committed as `3e04755`, ChatGPT's review asked for three cases before the workshop updater is switched or a real client is updated: `verify` catches a second edit after an accepted one, an edited adapter deleted upstream is a conflict, and a new managed path colliding with a project file is a conflict. In both conflict cases the client must stay byte-for-byte unchanged. Pablo passed the review on.

## What the tests found

The tests were written first and run against `3e04755`:

| Case | Before this change |
| --- | --- |
| Second edit after an accepted one | Already detected by `verify` and by `update --verify` |
| Edited adapter removed upstream, client with a receipt | Already a conflict, client unchanged |
| Edited adapter removed upstream, client without a receipt | **No conflict**: the update went ahead and left the adapter in place |
| Unedited adapter removed upstream, client without a receipt | **Not deleted**: a removed skill's adapters stayed forever |
| New adapter and new `asdg/` file colliding with project files | Already two conflicts, but the adapter message read "Cannot tell whether ASDG generated this adapter or it was edited", which misdescribes a project's own file. The test stopped at that wording, before its byte-for-byte check |

Without a receipt, the planner adopted current adapters but never retired old ones, because only receipt entries could authorize a deletion.

## What changed

- **Retiring adapters without a receipt.** In `update`, an adapter that the previous package rendered (its installed templates, or the package rebuilt from history) and the new package does not is deleted while it still holds that rendering. An edited one is a conflict. `push-replace` is unchanged.
- **The unknown-origin conflict** now reads `Existing file not known to be ASDG-generated; reconcile it before updating`.
- **Five tests** in `test_sync.py` and a shared `assert_update_refused` helper. It requires exactly the expected conflicts, a refused apply, a byte-identical client tree and a clean `git status`.
- **Pages:** the integrations companion, the push-replace operator page and the test companion describe the new behavior, and the previous record points here.

## What was checked

| Check | Result |
| --- | --- |
| The five new tests before the engine change | 3 failed, as tabled above; 2 passed |
| The same tests after it | All pass |
| Sync, push-replace, install and mod suites | 136 run, none failed |
| Product suite | 424 run, none failed, 8 skipped |
| Workshop suite | 7 run, none failed |
| Integrity after recording | Pass; receipts appended, manifest refreshed |

## Not done

- No real client was touched, and `asdg2-update-client` still uses `push-replace`.
- An empty folder may remain where removed adapters were; like `push-replace`, update never deletes directories.
- Committed as `affc186` on the review branch `claude/bold-planck-tz14vw` only; it is not merged.
