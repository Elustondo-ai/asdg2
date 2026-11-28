# Coordinate ASDG replacement and update

[Source: cli_push.py](cli_push.py) joins source/ownership validation, client integration rendering and recoverable transactions into the `push-replace` and `update` commands.

![Preview, locked recheck, backup/write, verification and publication remain distinct phases.](../../docs/images/push-replace-flow.svg)

| Collaborator | Responsibility |
| --- | --- |
| [Inventory](cli_push_inventory.md) | Strict JSON, source integrity, ownership and target binding. |
| [Integrations](cli_push_integrations.md) | Shared blocks, TOML, hooks and native adapter files. |
| [Transaction](cli_push_transaction.md) | Cooperative lock, durable backups, publication and recovery. |
| [Project](cli_project.md) | Initialized-client structure and integration status. |

## Interface

`preview(source_path, target_path, *, strategy='replace')` returns a timeless plan with exact bytes, hashes, conflicts, audit intent and verification inputs. The source is the canonical Git root; its package may sit at that root or in its `asdg/` folder, and both produce the same plan apart from the records that name the source commit. `replace(..., apply=False, expected_plan=None, strategy='replace')` previews or requires the exact digest, rechecks under the lock and executes.

With `strategy='update'`, `asdg/` follows upgrade's baseline and classifier: a file still at its baseline takes the package's bytes, a local-only edit is kept, and an edit on both sides is a conflict. Adapters follow the integration planner's update rule. A client without a receipt whose `asdg/` moved past the package that generated its adapters gets that package rebuilt from the source's history, found by the manifest hash in its binding. The report adds `kept_local`, `distribution_baseline` and `adapter_baseline`, and the plan basis also binds the strategy, target HEAD and both baselines. Kept edits are recorded as `accepted_local_sha256`.

`recover(target, transaction_id, mode)` resumes the saved transaction or requests guarded rollback. `verify_payload(root, verification)` checks bytes/modes, preserved evidence, target identity and integrations before publication, honouring the plan's kept edits. `verify_installed(target)` checks recorded ownership and client structure; a whole file may hold its installed or its accepted bytes.

`serializable(report)` represents bytes as base64 for JSON. `render(report)` summarizes changes, conflicts, recovery or verification. The CLI handles exceptions as operational failure.

## State and effects

Ownership has no clock value and no machine path: the receipt records only the portable target, so it can be committed and used from any clone, while each plan still binds the full worktree identity. Material equality excludes transaction provenance so repeat runs do not recursively replace receipts. The plan binds fixed audit intent; timestamps and realized ledger bytes belong to execution.

The synchronization record remains an `upgrade` with a `push-replace` or `update` method, preserving other upstreams; its file hashes stay the package's, so a kept edit keeps the package version as its baseline. A matching commit establishes build identity; a working snapshot removes stale attribution. Project binding, sprint state and documents remain unchanged.

Unproven ownership, unsafe paths, incompatible state, ambiguous integrations, stale plans and conflicting recovery raise `Conflict`. Native sessions, discovery and trust remain separately observable. See the [operator guide](../../docs/push-replace.md).
