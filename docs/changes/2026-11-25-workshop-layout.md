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
- **Commit `bfddd35`, the workshop root.** A root [AGENTS.md](../../AGENTS.md), README and `.gitignore` for maintainers. The product's entry file and README no longer say the product is the repository root; two receipts were appended and the manifest refreshed.

## What was checked

| Check | Result |
| --- | --- |
| `python3 asdg/scripts/check.py --integrity` from the root | Pass |
| Full test suite on the pure move | 389 run, none failed, 14 skipped |
| Full test suite on commit `bfddd35` | 389 run, none failed, 14 skipped |
| Building a distribution from the new layout | A ZIP with one `asdg/` folder and 501 entries, carrying a build record for commit `3e6c0d0` |
| Installing into a throwaway sandbox client with one JavaScript file, Claude integration | Preview, then apply: 565 files written; `verify` reports the structure as good; 24 `asdg-*` skills present; build recorded as `bfddd35` |
| The same into a second sandbox client, Codex integration | 583 files written; 13 role agents and 23 `asdg-*` skills present; `verify` reports the structure as good |
| An agent session in a sandbox, and upgrading an existing client | Not done |

No script needed changing for these: the tools already locate the product either at a root or in an `asdg/` folder.

## What does not fit yet

- **Five tests are skipped that ran before.** The provider identity tests need the product at the Git root.
- **Two role-based tools do not recognise the workshop:** the write checker's provider identity and the provider-component policy. Both belong to the role system that no longer applies here; they need a decision to remove or adapt them.
- **Installing needs the canonical origin.** The source's `origin` must name `Elustondo-ai/asdg`. This checkout has no `origin`, so the sandbox test used a scratch copy with that address set. Real installs work once this repository takes over the canonical name.
- **Nothing but the instructions stops `init` here.** The CLI sees the root as an uninitialized client; a guard in the CLI is worth adding.
- **Workshop-only files still sit inside `asdg/`:** 249 tracked files that are not shipped, mainly `docs/migration`, `docs/asdg` and `components/video-builder`. They could move to the root later.
- **Text still written for the old root:** about a dozen pages give commands relative to the old root, and the licence file is only inside `asdg/`.

## State

Local only. Nothing is pushed, this checkout has no remote it can push to, and the old repository is unchanged by this work.
