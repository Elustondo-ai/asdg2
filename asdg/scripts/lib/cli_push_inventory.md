# Replacement inventory boundaries

The replacement planner needs exact package membership and a verified client binding before it can decide which files to touch. This module reads those inputs without importing any installed client Python code. It never writes a file or changes Git state.

| Collaborator | Responsibility | Information passed onward |
| --- | --- | --- |
| Canonical package and manifest | Name exact portable files and bind their bytes. | `validated_source` freezes bytes, source identity, catalog and generator digests. |
| Client project, sprint and lifecycle | Establish the initialized target and compatible preserved state. | `target_identity` returns root, normalized Git identity, common directory and binding hash. |
| Existing index and manifest | Identify a reviewable first-adoption inventory. | `legacy_distribution_inventory` returns exact paths and evidence hashes; unknown neighbors are excluded. |
| Ownership receipt schema | Constrain recorded categories, selectors and original values. | `validate_ownership` rejects unknown fields, overlaps, foreign clients and preserved-state targets. |
| Replacement planner | Compare validated inventory with incoming payload. | The planner binds all observed bytes into its plan and obtains explicit apply intent. |

## Public interface

`validated_source(source)` accepts the canonical Git root, with the package either at that root or in its `asdg/` folder, as in the workshop layout; the package folder itself is refused as a source, and so is a nested repository there. It requires an exact manifest, a canonical origin, a committed HEAD and the thirteen lifecycle identities. Two origins are accepted: the canonical repository `Elustondo-ai/asdg2` and its former name `Elustondo-ai/asdg`, the same names `metadata/distribution.json` declares. `identity.repository` records the one the commit came from, and receipts written under the former name stay valid. The returned `files` mapping is package-relative bytes in both layouts, with `core` and `prefix` naming where the package was found; `identity` records repository, package and manifest digests, with a commit only when the entire package matches that commit. Dirty package snapshots remain usable after manifest reconciliation, with `commit: null`.

`target_identity(root)` requires an initialized embedded client at its Git worktree root. Its repository is the normalized origin, or `local/<project ID>` for a client never pushed anywhere. It validates project layout and reads sprint/lifecycle through the executing distribution's validators. It preserves their bytes and rejects either canonical repository as a client.

`legacy_distribution_inventory(root, source=None)` requires a matching installed index/manifest shape and a manifest-bound index hash. When a source is supplied, descriptor and catalogue hashes must match current canonical bytes or a historical delivery. Its candidate list is local unauthenticated evidence, reviewed by the exact apply plan; it cannot authenticate historical ownership.

`validate_ownership(value, target=None, clients=None)` enforces the packaged closed JSON schema plus exact category destinations, selectors, original-value hashes and overlap rules. An `accepted_local_sha256` is allowed only on a whole file and must differ from its installed hash. An optional target must match the receipt's `portable_target`: repository, project ID and binding hash, which every clone and worktree of the project shares. Machine paths are not compared, so another developer's clone can update. Optional clients require an exact selection. `load_ownership` reads the client record or returns `None` when absent. Receipt validity never establishes human approval.

`read_safe`, `safe_relative`, `strict_json`, `canonical` and `digest` supply shared read-only primitives. Paths must be normalized and exact; symlinks, multiple hard links, nested repositories, malformed JSON and duplicate keys raise `cli_files.Conflict`. Shared JSON/TOML values hash canonical JSON; marked blocks hash UTF-8 text.

The file readers inspect paths and opened file identities. They are conservative checks, not a sandbox against arbitrary hostile concurrent filesystem changes. The transaction layer must recheck dependencies under its own cooperative lock.

Tests are described in [inventory acceptance](../../tests/test_push_inventory.md). The complete replacement command owns writes, backups and recovery separately.
