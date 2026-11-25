---
name: asdg-meta-update-client
description: Update a project that already has ASDG to the product in this workshop, using push-replace with an exact previewed plan. Use only when the human asks and names the project.
disable-model-invocation: true
---

# ASDG Meta: update a client project

Use this after the product changed here and a project that already has ASDG should receive it. For a project with no ASDG yet, use `asdg-meta-sandbox`.

## Before you start

- **The human names the project.** Never choose one yourself, and never use this repository as the target.
- **This repository has nothing uncommitted.** The source must be a committed state, so the update is tied to a commit.
- **Use this repository's own CLI**, not the one installed in the project.

## Steps

1. Preview. It writes nothing:

   ```bash
   python3 asdg/scripts/cli.py push-replace --source "$PWD" --target /path/to/project --dry-run --json
   ```

2. Read the preview and tell the human: how many files would change, which ones, and every conflict. Stop if there is any conflict; do not work around it.

3. Apply the exact plan, using the `plan_id` from that preview:

   ```bash
   python3 asdg/scripts/cli.py push-replace --source "$PWD" --target /path/to/project --apply --plan PLAN_ID
   ```

4. Verify, then preview once more. The second preview must have nothing to do:

   ```bash
   python3 asdg/scripts/cli.py push-replace --target /path/to/project --verify --json
   ```

## Things to know

- **A stale plan is refused.** If the source or the project changed after the preview, preview again.
- **An interrupted update can be resumed or rolled back** with `--recover`; follow what the command reports and do not repair files by hand.
- **`upgrade` is the careful alternative.** It compares file by file against what the project last adopted and stops on any conflict, where `push-replace` replaces what ASDG owns. Use `upgrade` only when the human asks for it.

## Report

Say what changed in the project, that its own files are untouched, after checking with `git status`, and that nothing is committed there.
An update that verifies has correct files. It does not show how an agent behaves in that project.
