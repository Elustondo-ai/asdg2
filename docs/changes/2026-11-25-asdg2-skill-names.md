# One name for the project and its skills: asdg2

The repository's own skills were first called "ASDG Meta" and named `asdg-meta-*`. Pablo simplified this on the same day: there are two names and no third. ASDG is the methodology, in the `asdg/` folder. asdg2 is the project that develops it, and everything that belongs to that project carries its name.
The layout is pictured in [the asdg2 folder's overview](../../asdg2/README.md).

## What changed

| Before | After |
| --- | --- |
| Folder `meta/` | Folder `asdg2/` |
| Skills `asdg-meta-check`, `-record-change`, `-build`, `-sandbox`, `-update-client`, `-publish` | `asdg2-check`, `asdg2-record-change`, `asdg2-build`, `asdg2-sandbox`, `asdg2-update-client`, `asdg2-publish` |
| "ASDG Meta" and "meta project" in the instructions | "asdg2", or "the project that develops ASDG" |

The helper scripts, the tests and what each skill does are unchanged. The registrations for Claude Code and Codex were regenerated, and the old ones removed.

## Things to know

- **Locally the path reads `asdg2/asdg2/`** when the repository folder is also called asdg2: the first is the repository, the second its own tools. Next to it, `asdg2/asdg/` is the product.
- **`asdg2-` and `asdg-` differ by one character.** They never appear together: a client project has only `asdg-` skills, and this repository registers only `asdg2-` skills.
- **Two earlier records keep the old names** in their text, each with a note pointing here. Their links were updated.

## What was checked

| Check | Result |
| --- | --- |
| The repository's own tests, `asdg2/tests` | 7 run, none failed |
| Registration check | Current for all six skills, for both tools |
| Links in the root documents, `asdg2/` and the change records | All resolve |
| Product files | None changed; the integrity check passes, so the product tests were not rerun |
| `/asdg2-check` followed from start to finish by an agent in a new Claude Code session | On commit `6f63ecc`: integrity passes; product tests 396 run, none failed, 14 skipped; this repository's tests 7 run, none failed. The agent compared the skipped count with the latest record, as the skill asks, and edited nothing |
| The skills appearing as `/asdg2-…` in a new session | Seen by Pablo in a new Claude Code session in this repository: all six are listed, each with its description. Codex was not checked |
