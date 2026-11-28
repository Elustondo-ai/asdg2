---
name: asdg-update
description: Prepare and explicitly apply an existing project's ASDG update from a selected local canonical distribution, methodology files and client adapters in one exact plan. Keeps local edits whose upstream is unchanged; never updates automatically.
---

# Update an existing ASDG installation

Bring a selected methodology distribution into this project, including discoverable commands when the supported integration engine can add them safely.
Use only for an explicit human update request; a request to explain, create or prepare this skill does not authorize applying an update.
Read client instructions, [session policy](../asdg-focus/session-policy.md) and [synchronization](../../docs/synchronization.md). Require explicitly selected ASDG Admin for methodology maintenance; never select Admin automatically.
Preserve the conversation's role, subject, attitude, title and project binding. Updates assign no project work and start no sprint.
This skill drives the `update` command: one plan and one transaction for `asdg/` and the adapters. It reproduces none of its file writes.

## Establish source and target

Resolve the client root as `../../..` from this canonical skill directory. Verify the actual target Git root, ASDG binding and recorded client integrations.
Use the human-selected local canonical root and distribution. Ask for missing source/version choices; never fetch, clone, download, publish or select a newer release automatically.
Inspect source and target Git status, HEAD and origin without changing them. Verify the selected source manifest with its own `scripts/check.py --integrity` (standalone source); matching hashes are not release approval.
Explain whether the source is a local candidate or a published release, including version, source commit, manifest/snapshot hashes and any working-tree differences. Same version strings never prove identical content.
The update engine requires both roots to have HEAD and identifiable origins, and the source to be the canonical repository. If either is missing, stop dependent application, report the prerequisite and preserve Git state; do not commit, stage, add a remote or fake identity.
When blocked, offer a read-only content comparison with hashes as preparation only. It is not an executable approval plan; do not bypass the engine with manual copying, replacement extraction or a fabricated baseline.
For a client that lacks this skill, explain how to read this canonical workflow from the selected trusted source; do not claim it is discoverable until installed.

## Preview one plan

Run the selected source's own CLI (`asdg/scripts/cli.py` in the workshop layout): `update --source <canonical-root> --target <client-root> --dry-run --json`, passing arguments safely.
The plan covers `asdg/` and the recorded clients' adapters and managed sections. It never adds a client, changes hook trust or touches application files, `docs/asdg/` or project state.
Present every change, every `kept_local` path and every conflict, with the exact `plan_id`, source identity and target; for a legacy client, name the `adapter_baseline` rebuilt from canonical history. Keep the detailed report accessible.
Files ASDG generated are refreshed. A local edit is kept, with a warning, only when its upstream version is unchanged since the baseline; the receipt records it, so `verify` accepts it.
Any conflict blocks the whole apply: an edit whose upstream also changed, a file whose origin cannot be established, or an edited file removed upstream. Present both versions for a bounded human decision; never force, delete local work or refresh a manifest to manufacture success.
A request to prepare an update stops at the reviewable preview. Obtain explicit approval of its exact plan before applying; prior install approval, invocation, matching hashes or a version label is not that decision.

## Apply

After approval, repeat with `--apply --plan <plan_id>` instead of `--dry-run`; changed inputs require a fresh preview and decision. Report actual written paths, kept edits and the adoption receipt.
The apply is one transaction with backups; a failed verification rolls back. Resume or roll back an interrupted run with `--recover <transaction>` as the command reports; never repair files by hand.
The same update recovers a client left with a newer `asdg/` beside older adapters by the former upgrade-then-init path.
`push-replace` discards local edits to files ASDG owns. Use it only when the human wants them reset and its preview shows every replacement is intended.

## Verify and hand off

Run the target's `asdg/scripts/cli.py verify --json`. Report package integrity separately; retained local methodology edits may differ from the incoming delivery manifest without being permission to overwrite them.
Check installed selected-client adapter links resolve to the target's canonical Help and Update skills; report absent adapters precisely. Never edit internal app configuration, databases or discovery caches.
Structural verification proves installed files only. Claim native discovery and invocation only if observed; otherwise ask the user to refresh the client skill list or reopen the project and try `$asdg-help` in Codex or `/asdg-help` in Claude.
Report intended, applied, pending and verified states separately with exact source/plan receipts. Point to Status for the user's next assessment; do not invoke team creation, alter sidebar order, approve documentation or start work.
No commit, push, release, deployment, permission change or project-state migration is authorized by this utility.
