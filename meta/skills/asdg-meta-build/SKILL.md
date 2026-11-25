---
name: asdg-meta-build
description: Build the ASDG package from this workshop repository as a ZIP file with its checksum, tied to the current commit. Publishes nothing.
---

# ASDG Meta: build the package

Use this when someone needs the product as a file: to install it into a project by hand, to inspect exactly what would ship, or as the first step of `asdg-meta-sandbox` and `asdg-meta-publish`. It writes a ZIP outside the repository and changes no tracked file.

## Steps

1. Make sure the product is consistent. The build refuses a tree that does not match its manifest:

   ```bash
   python3 asdg/scripts/check.py --integrity
   ```

2. Build into a folder outside this repository. The command prints the path of the ZIP and the build line:

   ```bash
   python3 asdg/scripts/build_distribution.py --output /tmp/asdg-package
   ```

3. Look at what was built before handing it to anyone:

   ```bash
   unzip -Z1 /tmp/asdg-package/asdg-*.zip | cut -d/ -f1 | sort -u
   ```

   The only top-level entry must be `asdg`. Nothing from `meta/`, `docs/changes/` or the root instructions belongs in the package.

## Things to know

- **A build is tied to a commit only when the product files equal that commit.** With uncommitted product changes the tool prints `UNATTRIBUTED` and the ZIP carries no build record. Commit first when the package is meant for a real project.
- **The build line identifies the package**, for example `ASDG build 2026-11-25T15:55:46Z · 3de627f`. A project that installs it shows the same line in its status.
- **A `.sha256` file is written beside the ZIP.** Give both to whoever receives the package.
- **If the integrity check fails**, the change has not been recorded yet. Use `asdg-meta-record-change`, then build.

## Report

Give the path of the ZIP, the build line, and whether the build is tied to a commit. Say that nothing was published: the file exists only on this machine.
