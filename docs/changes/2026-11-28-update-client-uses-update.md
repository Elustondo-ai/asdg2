# asdg2-update-client uses update

Pablo asked to switch the workshop's client updater to `update`, now that the [single update path](2026-11-28-single-update-path.md) and its [edge cases](2026-11-28-update-edge-cases.md) are in place.
Until now [`asdg2-update-client`](../../asdg2/skills/asdg2-update-client/SKILL.md) ran `push-replace`, which overwrites a project's edits to files ASDG owns.

## What changed

- **The skill runs `update`** with the same four steps: preview, report, apply the exact plan, then verify and preview again.
- **The report step now names** every kept local edit, every conflict, and the commit its adapters were recognized from when that applies.
- **"Things to know" now says** what `update` keeps and refuses, and that a stranded project needs a full clone of the workshop. It also says that `upgrade` alone leaves adapters behind, and that `push-replace` is reserved for an explicit reset.
- **Step 4 now shows its second preview command,** which it described before without showing it.
- **The adapters** in `.claude/skills/` and `.agents/skills/` were regenerated with `register_skills.py` for the new description. No product file changed.

## What was checked

| Check | Result |
| --- | --- |
| The skill's four commands, from this repository at `9f18ec6`, against a disposable client with both integrations and one committed edit to an adapter | Preview: ASDG's two records to add, the edit under `kept_local`, no conflicts. Apply kept the edit; `--verify` passed; the second preview had nothing to do. The client's own file was untouched |
| Workshop suite, including that registration is current and the skill is within 50 nonblank lines | 12 run, none failed |
| Product integrity | Pass; no product file changed |

## Not done

- No real client was updated with the switched skill.
- Committed as `a7c14ea` on the review branch `claude/bold-planck-tz14vw` only; it is not merged.
