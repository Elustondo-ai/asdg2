# Promote and upgrade integration tests

[Source: test_sync.py](test_sync.py) exercises both operations in disposable Git repositories with distinct origins and embedded methodology metadata.
The suite uses actual filesystem changes and CLI subprocesses; no real repository, remote service or model is modified.

![Tests exercise comparison, preview and explicit application while preserving client-owned areas.](../docs/images/synchronization.svg)

| Fixture or collaborator | Responsibility |
| --- | --- |
| `SyncTests.setUp`, `commit`, `refresh`, `edit` | Create temporary repositories, controlled baselines, versioned files and source/local variations. |
| `git`, `tree` | Inspect local Git and exact non-Git bytes for preservation checks. |
| `preview`, `apply`, `row` | Call the shared synchronizer, pass the reviewed digest and locate a reported path. |
| `cli`, `install_a_then_commit_b` | Run a repository's own CLI as the documented update does; install the real package A with both clients, then commit B, which changes one skill template. The canonical fixture carries the asdg2 name, which update requires; no network is used. |
| `edit_client`, `update`, `assert_current` | Commit a genuine local edit; preview and apply one update; check both changed adapters, `verify` and a second update and upgrade preview with nothing to write. |
| Portable CLI and selected package | Test parser modes and a real initialized Codex/Claude client's version upgrade and structural verification. |
| Existing file transaction | Inject failed creation/stream setup, an interrupted partial write and a replacement failure after deletion; verify cleanup, descriptor closure, prior-write rollback and preservation of unrelated replacement inodes. |

Checks cover identical copies, new/updated/deleted files, local-only edits, conflicting edits, untracked collisions and deletion protection.
Missing/invalid/nested roots, missing origins, identity/version/binding errors, malformed catalogues and corrupt adoption records fail safely.
Dry runs preserve tree bytes and Git index; stale/missing plan digests and stale canonical manifests block apply.
Manifest freshness tests distinguish working snapshots from manifest-matched content in JSON, console and adoption records without inferring validation or approval.
Upgrade writes the client's `metadata/build.json` only when the canonical bytes equal HEAD and removes a stale record otherwise.
A canonical repository that changes its name and declares the former one keeps a pilot's adoption and promotion records; an undeclared rename is refused as a foreign source. Repeated apply is idempotent. Source and target are exercised in both directions; application files, client evidence, workflow state and integrations remain intact.
Older tracked-only pilots use exact shared delivery manifests; absent or ambiguous historical ancestry blocks different existing content. Current endpoint manifests take precedence over older archives.
The full-package fixture explicitly previews and approves initialization before testing synchronization.
A full-package upgrade changes version metadata and runtime version, then runs the target's own `verify` while preserving all non-distribution bytes.
Temporary fixtures clean up themselves. These checks do not prove native agent invocation, hook trust, human approval or release readiness.

Run `python3 -B -m unittest discover -s asdg/tests -p test_sync.py -v` from the repository root.

The standalone regression exercises upgrade from a root canonical source and promotion back into it, preserving consumer application bytes and preventing a nested canonical `asdg/` directory.

## Update path after a template change

`test_one_template_change_upgrades_without_conflict` checks the fixture: `upgrade` from A to B changes only that template and the manifest, without conflict.
`test_documented_update_refreshes_adapters_after_one_template_change` is the regression for the former two-step path, `upgrade` then the client's `init`, which refused to refresh the changed adapters. It now runs the [Update skill](../skills/asdg-update/SKILL.md)'s single `update` and keeps every original assertion.
`test_update_recovers_a_client_stranded_by_upgrade_then_init` first strands a client with the old path, confirming that `init` refuses and `verify` fails, then recovers it: A's adapters are rebuilt from canonical history and refreshed, with nothing kept as a local edit.
`test_update_keeps_an_edited_adapter_whose_template_is_unchanged` keeps edited Codex and Claude adapters and an edited `asdg/` document whose upstream did not change; `verify` accepts them.
`test_update_reports_a_conflict_before_writing_when_an_edited_adapter_changed_upstream` gets one conflict, a refused apply and a byte-identical client.
`test_verify_detects_a_second_edit_after_an_update_kept_the_first` edits a kept adapter and document again: `verify` and `update --verify` both report them.
`test_update_removes_the_adapters_of_a_skill_removed_upstream` deletes the three unedited adapters of a skill B removes, on a client without a receipt.
`test_update_serves_a_client_without_a_git_remote` updates a client whose remote was removed, named `local/pilot-s-project`, while `upgrade` still refuses it.
`test_update_serves_another_clone_of_a_client_whose_receipt_names_another_folder` gives a receipt another machine's paths, clones the client elsewhere and updates the clone; the new receipt holds no machine paths.
The two `test_update_conflicts_on_an_edited_adapter_removed_upstream` tests, without and with an earlier receipt, and `test_update_conflicts_when_a_new_managed_path_collides_with_a_project_file`, for an adapter and an `asdg/` file, use `assert_update_refused`: exactly the expected conflicts, a refused apply and a byte-identical client with nothing uncommitted.
