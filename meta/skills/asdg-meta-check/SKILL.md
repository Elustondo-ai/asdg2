---
name: asdg-meta-check
description: Check the ASDG product in this workshop repository. Runs the integrity check and the test suites, then reports what passed, failed, was skipped and was not run.
---

# ASDG Meta: check the product

Use this in the workshop repository after any change under `asdg/` or `meta/`, and before saying a change is done. It reads and runs tests; it changes no file.

## Steps

1. From the repository root, run the integrity check:

   ```bash
   python3 asdg/scripts/check.py --integrity
   ```

2. Run the product's tests. They take about four minutes, so run them in the background and wait for the result:

   ```bash
   python3 -B -m unittest discover -s asdg/tests
   ```

3. Run the workshop's own tests:

   ```bash
   python3 -B -m unittest discover -s meta/tests
   ```

## Things to know

- **Do not edit files under `asdg/` while the product tests run.** Some tests compare the tree with the manifest, and an edit in the middle causes false failures.
- **An integrity failure right after an edit is expected.** The manifest still describes the old bytes. It goes away when the change is recorded with `asdg-meta-record-change`; any other integrity failure is real.
- **Compare the skipped count** with the latest record in `docs/changes/`. Some tests skip for known reasons, such as optional libraries; a count that changed needs an explanation.
- **The older tests in `asdg/00-governance/tests` are not part of this check.** They expect an earlier project layout and fail for that reason.

## Report

Say plainly, with numbers: tests run, failed and skipped for each suite; the integrity result; and anything you did not run. A new test should be shown to fail without the change it protects.
Passing checks is evidence, not approval. Do not commit or push because the checks pass.
