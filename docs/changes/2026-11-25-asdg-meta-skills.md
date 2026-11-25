# ASDG Meta: the workshop gets its own skills

> **Renamed later the same day.** The skills went from `asdg-meta-*` to `asdg2-*` and the folder from `meta/` to `asdg2/`. This record keeps the names used when it was written; see [the rename](2026-11-25-asdg2-skill-names.md).

The workshop repository had instructions but no skills of its own: typing `/` in it showed nothing for ASDG, because the product's skills are source text here and are only installed in client projects.
Pablo chose not to bring the ASDG Admin role into the workshop, and to give it its own skills instead, under the name ASDG Meta. The picture is in the [ASDG Meta overview](../../asdg2/README.md).

## What was added

- **Four skills**, written once in `meta/skills/` and named `asdg-meta-` so they cannot be mistaken for the product's `asdg-` skills:
  `asdg-meta-check`, `asdg-meta-record-change`, `asdg-meta-sandbox` and `asdg-meta-update-client`.
- **Two tools** in `meta/tools/`. `record_change.py` appends receipts for changed product documents, refreshes the manifest and runs the integrity check; this had been done by hand five times on the same day. `register_skills.py` writes the thin adapters that register the skills for Claude Code and Codex.
- **Seven tests** in `meta/tests/`, with a companion page for each source file.
- **The root instructions** now name these skills in "How to work" instead of describing the steps.

## Choices made

- **Each skill came from work actually done by hand that day**, not from a list of ideas.
- **The two skills that write into another project run only when a person asks.** They carry `disable-model-invocation: true` for Claude Code and an explicit-only policy for Codex.
- **The adapters are generated, never edited.** A test fails when an adapter differs from its source, which is the same "one shared source" principle applied to the product on the same day.
- **Nothing is inside `asdg/`.** A test checks that no path in the product's package list belongs to ASDG Meta.

## What was checked

| Check | Result |
| --- | --- |
| Workshop tests, `meta/tests` | 7 run, none failed |
| Registration check | Current for all four skills, for both tools |
| Links in the root, `meta/` and adapter files | All resolve |
| `record_change.py --dry-run` on this change | Nothing to record, as expected: no product file changed |
| Product integrity and full product test suite | Pass; 394 run, none failed, 14 skipped |
| The skills appearing in a new Claude Code or Codex session in this repository | Not verified; it needs a new session |

## What is not done

- **No skill has been run by an agent yet.** The steps in them were each done by hand on this day, but not by following the skill text in a fresh session.
- **Only four skills exist.** Committing, pushing and reviewing a change are still described in the root instructions only.
- **The workshop still shows as an uninitialized client to the product's CLI**, and the two role-based tools noted in the layout record are unchanged.
