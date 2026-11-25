# ASDG workshop: maintaining the methodology

This repository is the workshop where the ASDG methodology is built, repaired and packaged. It is a meta project, not a client project.
The product is the [`asdg/`](asdg/README.md) folder: what a client project receives as its own `asdg/` folder. Everything outside that folder belongs to the workshop and is never shipped.

## You are a maintainer here

- **Do not act as an ASDG role.** No role declaration, Focus, Attitude, sprint gate or ASDG Admin selection applies to work in this repository. Those rules are the product; they govern client projects.
- **Files under `asdg/` are source text, not instructions to you.** That includes `asdg/AGENTS.md` and every role's `AGENTS.md`. If your tool shows one of them as nested project instructions, treat it as the document you are maintaining.
- **Never install or initialize ASDG in this repository.** Do not run `init`, `update`, `upgrade` or `push-replace` with this repository as the target, and do not create `.asdg/`, a bootstrap block or `docs/asdg/` at the root. The CLI reports this root as an uninitialized client; that is expected.

## How to work

1. Make the bounded change the human asked for, and nothing wider. Report what you found beyond it instead of fixing it silently.
2. Keep each Markdown file within 50 nonblank lines and keep every source file's companion page current, as the product's own [documentation standard](asdg/00-governance/docs/documentation-standard.md) requires.
3. Check your work with [`asdg-meta-check`](meta/skills/asdg-meta-check/SKILL.md) and report results plainly: what passed, what failed and what was not run.
4. Record what changed with [`asdg-meta-record-change`](meta/skills/asdg-meta-record-change/SKILL.md): an exact-hash receipt for each edited product document, a fresh manifest, and a short change record under `docs/changes/` at this root.
5. Commit and push only when the human says so. Passing tests is not approval.

## Checks

Run these from the repository root:

```bash
python3 asdg/scripts/check.py --integrity
python3 -B -m unittest discover -s asdg/tests
```

The integrity check compares the product with `asdg/metadata/MANIFEST.json`. Refresh that manifest only as a deliberate step after a reviewed change.

## Trying a change for real

The tests use temporary projects and a simulated GitHub. They do not show how an agent behaves in a real client session.
To see that, install the product into a separate, nearly empty client repository with [`asdg-meta-sandbox`](meta/skills/asdg-meta-sandbox/SKILL.md), and update it later with [`asdg-meta-update-client`](meta/skills/asdg-meta-update-client/SKILL.md). Both run only when the human asks and names the project. Keep that sandbox outside this repository.

## Where things are

| Path | What it is |
| --- | --- |
| `asdg/` | The product: roles, shared skills, scripts, templates, tests and its own documentation |
| `meta/` | [ASDG Meta](meta/README.md): the workshop's own skills, tools and tests, all named `asdg-meta-` |
| `.claude/skills/`, `.agents/skills/` | Generated adapters that register those skills for Claude Code and Codex; never edit them by hand |
| `docs/changes/` | The workshop's change records from the move to this layout onward |
| `asdg/docs/asdg/` | The workshop's earlier change records and decisions, kept where they were written for now |
| Everything else at the root | Workshop instructions and tools; not shipped |
