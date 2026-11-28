# The ownership receipt no longer names a folder

Pablo asked to update LifeBuckets with [`asdg2-update-client`](../../asdg2/skills/asdg2-update-client/SKILL.md). The copy on his Mac is not offered to cloud sessions, so the skill's first step ran on a fresh clone of `Elustondo-ai/lifebuckets` and stopped with `Ownership receipt belongs to another project binding or worktree`.
The committed receipt, `.asdg/installation-ownership.json`, recorded the Mac's absolute `root` and `git_common_dir`, and the receipt check compared them. Only that one folder could ever update. Another developer's clone, a CI checkout or a worktree would be refused, and so would every project adopted with `asdg init` once its receipt was committed. Pablo asked for this to be fixed first.

## What changed

- **`portable_target`** in `cli_push_inventory.py` is the project as every clone sees it: repository, project ID and binding hash. `validate_ownership` compares only that. A different repository, project or binding is still refused.
- **New receipts record only the portable target,** from both `update` and `push-replace`. Each plan still binds the full worktree identity, so a preview applies only to the worktree it inspected.
- **The receipt schema** no longer requires `root` and `git_common_dir`. Older receipts that carry them still validate, and the next update rewrites them without.
- **Pages:** the inventory and push companions, the push-replace operator page and two test companions.

## What was checked

| Check | Result |
| --- | --- |
| The receipt test, changed on purpose: another folder accepted; another repository, project ID or binding refused; a receipt without paths valid | Failed before the fix with the LifeBuckets error; passes after |
| New end-to-end test: a receipt naming another machine's folder, the client cloned elsewhere, package B updated into the clone | Failed before with that error. After: adapters hold B, `verify` passes, the new receipt has no paths, and a second preview plans nothing |
| Preview of the real LifeBuckets clone, from a staged copy of this change | No conflicts, nothing kept; 93 changes inside ASDG's own areas; the clone untouched |
| Push, sync, install, mod and portable suites | 198 run, none failed |
| Product suite | 426 run, none failed, 8 skipped (one new) |
| Workshop suite | 12 run, none failed |
| Integrity after recording | Pass; receipts appended, manifest refreshed |

## Not done

- LifeBuckets itself was not updated; Pablo will test the fix manually on his Mac.
- Committed on the review branch `claude/bold-planck-tz14vw` only; it is not merged.
