---
name: asdg-meta-sandbox
description: Install the ASDG product from this workshop into a separate sample project for a first real trial. Use only when the human asks and names the project.
disable-model-invocation: true
---

# ASDG Meta: first install into a sample project

Use this to try the product in a real project that has no ASDG yet. For a project that already has it, use `asdg-meta-update-client` instead.

## Before you start

- **The human names the project.** Never choose one yourself, and never use this repository as the target.
- **The project is a Git repository with nothing uncommitted**, on a branch the human made for the trial. Stop and say so if it is not.
- **This repository's product is committed**, so the package is tied to a commit.

## Steps

1. In this repository, build the package. It prints the path of a ZIP file:

   ```bash
   python3 asdg/scripts/build_distribution.py --output /tmp/asdg-package
   ```

2. In the sample project, unzip it. This creates the project's own `asdg/` folder:

   ```bash
   unzip /tmp/asdg-package/asdg-*.zip -d .
   ```

3. Still in the sample project, preview. Use `claude`, `codex` or `both`:

   ```bash
   python3 asdg/scripts/init.py --client both --dry-run
   ```

4. Tell the human what the preview would write, grouped by folder, before going on.

5. Apply that exact plan with the token from the preview, then verify:

   ```bash
   python3 asdg/scripts/init.py --client both --apply --plan TOKEN
   ```

   ```bash
   python3 asdg/scripts/cli.py verify
   ```

## Report

Say what was written, grouped by folder; that the project's own files are untouched, after checking with `git status`; and that nothing is committed there.
Say what is still untested: an agent session in that project, and creating its role team. Leave committing in the sample project to the human.
