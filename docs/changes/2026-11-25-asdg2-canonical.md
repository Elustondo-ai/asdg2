# asdg2 becomes the canonical repository

> **Renamed later the same day.** The skills went from `asdg-meta-*` to `asdg2-*` and the folder from `meta/` to `asdg2/`. This record keeps the names used when it was written; see [the rename](2026-11-25-asdg2-skill-names.md).

Pablo decided that this repository keeps the name `asdg2`: the methodology is ASDG, in the `asdg/` folder, and the project that develops it is asdg2. The old repository `Elustondo-ai/asdg` stays for now and will be retired later, after asdg2 has been tried in a sample project.
Until this change only `push-replace` accepted asdg2, as a temporary allowance. The layout itself is pictured in the [layout record](2026-11-25-workshop-layout.md).

## What changed in the product

- **The package names asdg2 as its canonical repository** in `asdg/metadata/distribution.json`, and lists the old name under a new key, `former_repositories`.
- **`upgrade`, `promote` and installing from a clone** read the canonical name from that file, so they follow it without code changes of their own.
- **A project installed under the former name is the same distribution.** `upgrade` and `promote` accept it and find its adoption and promotion records, which were written under the old name. An undeclared rename is still refused as a foreign source.
- **`push-replace` treats asdg2 as canonical and the old name as former.** Receipts written before the rename stay valid, and neither name can be a client.
- **Guides and commands** now name asdg2 and use paths from the workshop root, such as `asdg/scripts/init.py`.

## What changed in ASDG Meta

- **`asdg-meta-build`** builds the package as a ZIP tied to a commit.
- **`asdg-meta-publish`** replaces the product folder's old `asdg-publish`, which was never shipped to clients and assumed the old layout and the Admin role. It was adapted, not rerun: no release has been published from this layout.
- **A draft notice for the old repository** is in [the retirement page](../old-repository-notice.md), with the conditions for posting it. Nothing was changed in the old repository.

## What was checked

| Check | Result |
| --- | --- |
| Full product test suite | 396 run, none failed, 14 skipped |
| New tests: a renamed canonical keeps a client's records; the former name in `push-replace`; the package and the source check name the same repositories | Pass; the upgrade test fails without the change |
| Upgrade preview of a scratch copy of the Alice client, from asdg2 under its real name | Accepted, with baseline "adopted snapshot from github.com/elustondo-ai/asdg" |
| Installing from a clone of asdg2 under its real name, preview only | Accepted as a verified local clone of commit `78b5775`; 551 files planned; the sample project untouched |
| `push-replace` from commit `881c208` to LifeBuckets, a real client installed under the former name, at Pablo's request later the same day | No conflicts; 84 files added or changed, all inside ASDG's own folders; applied and verified; a second preview had nothing to do. The client now records both names as sources, and its application files have the same fingerprint before and after |
| `push-replace` from commit `78b5775` to `agentic-sandbox` | No conflicts; 35 files, all inside ASDG's own folders; applied and verified; a second preview had nothing to do |

## Seen in passing, not caused by this change

- **A promotion after an upgrade conflicts on the manifest.** In the test fixture, promote, then upgrade, then promote again reports one conflict on `asdg/metadata/MANIFEST.json`, with or without a rename.
- **asdg2 is private.** The product's README now points readers to an address most of them cannot open.

## What is not done

- **No `asdg-meta-promote` skill yet.** Promotion works in the tests, but the manifest conflict above should be understood before it becomes a routine step.
- **`asdg-component` and `asdg-presentation`** are also workshop-only skills still inside `asdg/skills/`. They have code, tests and references in shipped help, so moving them to ASDG Meta is a separate change.
- **The two role-based tools** named in the layout record still hard-code the old name and the old layout.
- **Alice and the website project were not changed.** The sandbox project and, later the same day, LifeBuckets were updated. Agent sessions have since run in the sandbox; none has been tried in LifeBuckets after its update.
