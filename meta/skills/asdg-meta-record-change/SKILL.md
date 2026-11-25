---
name: asdg-meta-record-change
description: Record a finished change to the ASDG product in this workshop repository. Appends exact-hash receipts, refreshes the manifest and writes the change record.
---

# ASDG Meta: record a change

Use this when a change under `asdg/` is finished and its tests pass. It makes the product consistent again and leaves a record a reviewer can read. It does not commit or push.

## Steps

1. Run `asdg-meta-check` first. The tests must pass; the integrity check may fail until step 3.

2. Preview what would be recorded, with one sentence that says what the change is:

   ```bash
   python3 meta/tools/record_change.py --scope "What this change does, in one sentence" --dry-run
   ```

3. Run it for real by removing `--dry-run`. It appends a receipt for each changed product Markdown file, refreshes `asdg/metadata/MANIFEST.json` and runs the integrity check, which must now pass.

4. Write the change record as `docs/changes/YYYY-MM-DD-topic.md`, in plain prose for a reader who was not there:

   - why the change was made, and who asked for it;
   - what changed, naming the commits once they exist;
   - what was checked, with the actual results;
   - what is not done or not verified.

   Keep it within 50 nonblank lines. Add a small diagram when it explains something a sentence cannot; otherwise link to one that exists.

## Things to know

- **The tool is safe to run twice.** It skips documents whose current bytes are already in the ledger.
- **Only Markdown under `asdg/` gets a receipt.** Code is covered by the manifest and by its tests.
- **Changed a source file?** Update its companion page in the same change; the companion then gets its receipt here.
- **The manifest records content, not approval.** Refreshing it does not make a change reviewed.

## After recording

Commit only when the human says so, and push only when the human says so. Until then, report the change as recorded and uncommitted.
