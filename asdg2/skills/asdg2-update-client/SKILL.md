---
name: asdg2-update-client
description: Update a project that already has ASDG to the product in this workshop, using update with an exact previewed plan. Use only when the human asks and names the project.
disable-model-invocation: true
---

# ASDG2: update a client project

Use this after the product changed here and a project that already has ASDG should receive it. For a project with no ASDG yet, use `asdg2-sandbox`.

## Before you start

- **The human names the project.** Never choose one yourself, and never use this repository as the target.
- **This repository has nothing uncommitted.** The source must be a committed state, so the update is tied to a commit.
- **Use this repository's own CLI**, not the one installed in the project.
- **The project has a commit,** and preferably its ASDG files are committed, so the update can be reviewed as a diff there.

## Steps

1. Preview. It writes nothing:

   ```bash
   python3 asdg/scripts/cli.py update --source "$PWD" --target /path/to/project --dry-run --json
   ```

2. Read the preview and tell the human how many files would change and which ones. Name every path in `kept_local`, and every conflict. If `adapter_baseline` is set, say that the project's adapters were recognized from that earlier commit. Stop if there is any conflict; do not work around it.

3. Apply the exact plan, using the `plan_id` from that preview:

   ```bash
   python3 asdg/scripts/cli.py update --source "$PWD" --target /path/to/project --apply --plan PLAN_ID
   ```

4. Verify, then preview once more. The second preview must have nothing to do:

   ```bash
   python3 asdg/scripts/cli.py update --target /path/to/project --verify --json
   python3 asdg/scripts/cli.py update --source "$PWD" --target /path/to/project --dry-run --json
   ```

## Things to know

- **`update` refreshes `asdg/` and the project's adapters in one transaction.** It keeps a project's own edit when that file's upstream version has not changed, and records it, so `verify` accepts it. An edit whose upstream also changed, a file of unknown origin, or an edited file removed upstream is a conflict, and nothing is written.
- **A project stranded by the former path,** newer `asdg/` files beside older adapters, is recovered by the same update. Its old adapters are rebuilt from this repository's history, so a shallow clone of the workshop is not enough.
- **A stale plan is refused.** If the source or the project changed after the preview, preview again.
- **An interrupted update can be resumed or rolled back** with `--recover`; follow what the command reports and do not repair files by hand.
- **Do not use `upgrade` alone:** it leaves the adapters behind. `push-replace` is the explicit reset; it discards local edits to files ASDG owns. Use it only when the human asks for it and its preview shows that every replacement is intended.

## Report

Say what changed in the project and which local edits were kept. Say that its own files are untouched, after checking with `git status`, and that nothing is committed there.
An update that verifies has correct files. It does not show how an agent behaves in that project.
