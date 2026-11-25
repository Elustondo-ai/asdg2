---
name: asdg-meta-publish
description: Publish a verified ASDG package from this workshop repository as a GitHub release with its checksum. Use only when the human asks to publish a named version.
disable-model-invocation: true
---

# ASDG Meta: publish a release

Use this only when the human asks to publish. A build, a commit, a passing test run or an earlier release is not a request to publish.
This procedure was carried over from the earlier provider skill `asdg-publish` and adapted to the workshop. It has not yet been run in this layout, so say so in your report and stop at the first step that does not behave as written.

## Before you start

- **Confirm the place.** The Git root is this workshop, its `origin` is `Elustondo-ai/asdg2`, and nothing is uncommitted.
- **Confirm the scope with the human:** which commit, which version, and whether it is a pilot. Pilots are published as pre-releases.
- **Read the releases that already exist.** Never move a tag, replace a published file or delete an older release.

## Prepare one versioned candidate

1. Choose the next unused version. Keep `asdg/metadata/distribution.json`, the `VERSION` in `asdg/scripts/lib/cli_model.py` and its companion page in agreement.
2. Keep the manifest that was actually shipped last time as `asdg/metadata/deliveries/<that version>.json`, taken from its published tag, and add it to the package file list. A locally refreshed manifest is not that delivery.
3. Update the installation links in `asdg/README.md` to the new version's ZIP and checksum. Leave past reports and records as they are.
4. Run `asdg-meta-check`, then `asdg-meta-record-change`, then `asdg-meta-build`.
5. Inspect the ZIP: one top-level `asdg` folder, the expected version, the manifest, and no workshop file, project state or credential inside.

If any file changes after step 4, repeat steps 4 and 5 before going on.

## Publish and verify

6. With the human's word for each: commit only the release changes, push, and create the tag on that exact commit.
7. Create the GitHub release, upload the ZIP and its `.sha256` file, and publish only after both uploads finish. Do not extract or type credentials; if the tools at hand cannot create the release, stop and say what is left for the human to do.
8. Verify from the outside: the tag points at the commit, the file names and sizes are right, the downloaded ZIP has the same SHA-256 as the local one, and the README links lead to those files.

## Report

Give the release address, the ZIP and checksum addresses, the source commit, what was verified and what was not. If anything failed part-way, keep what succeeded and name the exact remaining step.
A published release says the package exists. It does not say an agent behaves correctly with it.
