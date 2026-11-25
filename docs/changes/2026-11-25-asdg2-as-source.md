# asdg2 as a push-replace source, and the first test in a real project

After the [move to the workshop layout](2026-11-25-workshop-layout.md), the methodology is published as `Elustondo-ai/asdg2` while that repository takes over the original name. `push-replace` accepted only a source named `Elustondo-ai/asdg`, so it could not update a client from here. Pablo asked for asdg2 to be accepted.
The diagram in the layout record shows the pieces involved: the workshop, the product folder and a client project.

## What changed

- **Commit `e81eafc`.** The push-replace source loader accepts both names. It records the repository the commit actually came from, refuses either one as a client, and still refuses look-alike names.
- **Two tests added**, one for the loader and one end to end. Both fail without the change.
- **Not changed:** `upgrade`, `promote` and installing from a clone still accept only the original name.

## The test in a real project

The project is `agentic-sandbox`, a small Python project with eight tracked files and no ASDG, on a branch made for the experiment.

| Step | Result |
| --- | --- |
| First install by the ZIP route, package built at `3de627f`, both integrations | 131 files written besides the package; `verify` reports the structure as good |
| `push-replace` preview from this repository at `e81eafc` | Source recognised as `asdg2`; no conflicts; 13 files to change: the files of the new commit, three records, and a new `CLAUDE.md` |
| `push-replace` apply with that exact plan | Applied and verified |
| A second preview | Nothing to do |
| The project's own files | Untouched; nothing staged or committed |
| Full test suite on `e81eafc` | 393 run, none failed, 14 skipped |

## What this showed

- **The update loop works from this repository.** Change the product here, commit, then run `push-replace` with this repository as the source and the client as the target.
- **`init` and `push-replace` disagree about `CLAUDE.md`.** A first install with the Claude integration does not create it; `push-replace` then adds a three-line bridge that points Claude Code at `AGENTS.md`. One of the two is wrong, and it has not been decided which.
- **Still untested:** an agent session inside the project, and creating the role team there.
