# The workshop layout: the product moves into an asdg folder

Until 25 November 2026 the methodology sat at the repository root, so its entry file was both the product shipped to clients and the instructions loaded by anyone maintaining it. Maintainers were told to behave like roles in a client project.
Pablo decided to separate the two: the product lives in `asdg/`, exactly as a client receives it, and the root belongs to the workshop. This record describes that move as prepared locally.

```mermaid
flowchart LR
    subgraph W["Workshop repository"]
        R["Root: AGENTS.md, README, docs/changes<br/>for maintainers, never shipped"]
        P["asdg/<br/>the product"]
    end
    P -- "build or install" --> C["Client project<br/>its own asdg/ folder, same paths"]
    P -. "try a change for real" .-> S["Sandbox client<br/>a separate, nearly empty repository"]
```

*The product is the same folder in the workshop and in a client; only the root around it differs.*

## What changed

- **Commit `3e6c0d0`, a pure move.** All 749 tracked files went from the root into `asdg/` with identical bytes.
- **Commit `bfddd35`, the workshop root.** A root [AGENTS.md](../../AGENTS.md), README and `.gitignore` for maintainers. The product's entry file and README no longer say the product is the repository root.
- **Commit `4f8fb71`, one code fix.** `push-replace` required the package at the Git root of its source and failed from this layout. Its source loader now finds the package at the root or in `asdg/`. Two tests were added; both fail without the fix.

Every other command already located the product in either place, so nothing else needed changing.

## What was checked

| Check | Result |
| --- | --- |
| `python3 asdg/scripts/check.py --integrity` from the root | Pass |
| Full test suite on commit `4f8fb71` | 391 run, none failed, 14 skipped |
| Building a distribution | A ZIP with one `asdg/` folder and 501 entries, with a build record for its commit |
| Installing into a throwaway sandbox client, Claude integration | 565 files written, 24 `asdg-*` skills, `verify` good; a repeat install plans no change |
| Installing into a second sandbox client, Codex integration | 583 files written, 13 role agents, 23 skills, `verify` good |
| The ZIP route into a third sample project: build, unzip, preview, apply | Works without any GitHub address; `verify` good, 24 skills. The steps are in the root [README](../../README.md) |
| Upgrade preview on a scratch copy of the Alice client, from the old and the new layout | The same result file for file, except the one README this change edited; both report the same 11 conflicts |
| `push-replace` preview from this layout on the sandbox client, after the fix | Works: no conflicts, and it proposes the files of the fix commit |
| An agent session in a sandbox, and applying an upgrade to a real client | Not done |

## What does not fit yet

- **This repository has no GitHub home.** Installing and upgrading require the source's `origin` to name `Elustondo-ai/asdg`, so those tests used scratch copies with that address. Until this repository takes over the canonical name, the ZIP route is the one that works as it stands.
- **Five tests are skipped that ran before.** The provider identity tests need the product at the Git root.
- **Two role-based tools do not recognise the workshop:** the write checker's provider identity and the provider-component policy. Both belong to the role system that no longer applies here; they need a decision to remove or adapt them.
- **Nothing but the instructions stops `init` here.** The CLI sees the root as an uninitialized client.
- **Workshop-only files still sit inside `asdg/`:** 249 tracked files that are not shipped, mainly `docs/migration`, `docs/asdg` and `components/video-builder`.
- **Seen in passing, not caused by the move:** upgrading Alice reports 11 conflicts in either layout; `push-replace` would rewrite `CLAUDE.md` on a client that `init` has just installed; and the older tests under `asdg/00-governance/tests` fail in both layouts because they expect an earlier client layout.

## State

Local only. Nothing is pushed, this checkout has no remote it can push to, and the old repository is unchanged by this work.
