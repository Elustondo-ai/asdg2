# ASDG Meta: the workshop's own skills and tools

ASDG Meta is what a maintainer uses to work on ASDG itself. It lives outside the product folder `asdg/`, so none of it is ever shipped to a client project, and its skills all start with `asdg-meta-` so they cannot be mistaken for the product's `asdg-` skills.

```mermaid
flowchart LR
    S["meta/skills/<br/>one source per skill"] -- "register_skills.py" --> C[".claude/skills/<br/>adapters for Claude Code"]
    S -- "register_skills.py" --> X[".agents/skills/<br/>adapters for Codex"]
    S -. "use" .-> T["meta/tools/<br/>helper scripts"]
    P["asdg/<br/>the product, with no ASDG Meta inside"]
```

*Each skill is written once and registered for both tools. Nothing here enters the product, which stands apart.*

## The skills

| Skill | When to use it | Starts by itself? |
| --- | --- | --- |
| [`asdg-meta-check`](skills/asdg-meta-check/SKILL.md) | After any change, and before saying it is done | Yes |
| [`asdg-meta-record-change`](skills/asdg-meta-record-change/SKILL.md) | When a change is finished and its tests pass | Yes |
| [`asdg-meta-build`](skills/asdg-meta-build/SKILL.md) | To get the product as a ZIP file tied to a commit | Yes |
| [`asdg-meta-sandbox`](skills/asdg-meta-sandbox/SKILL.md) | To install the product into a sample project for a first trial | Only when asked |
| [`asdg-meta-update-client`](skills/asdg-meta-update-client/SKILL.md) | To update a project that already has ASDG | Only when asked |
| [`asdg-meta-publish`](skills/asdg-meta-publish/SKILL.md) | To publish a version as a GitHub release; not yet run in this layout | Only when asked |

In Claude Code type `/asdg-meta-check`; in Codex type `$asdg-meta-check`. The three that write outside this repository never start on an agent's own initiative.

## The tools

| Tool | What it does |
| --- | --- |
| [`record_change.py`](tools/record_change.md) | Appends receipts for changed product documents, refreshes the manifest and runs the integrity check |
| [`register_skills.py`](tools/register_skills.md) | Writes the adapters for both tools from `meta/skills/`, or checks that they are current |

## Adding or changing a skill

1. Write or edit `meta/skills/<name>/SKILL.md`. The name must equal its folder and start with `asdg-meta-`. Add `disable-model-invocation: true` to its front matter if it must run only when a person asks.
2. Register it, which rewrites the adapters:

   ```bash
   python3 meta/tools/register_skills.py
   ```

3. Run the workshop's tests:

   ```bash
   python3 -B -m unittest discover -s meta/tests
   ```

Never edit a file under `.claude/skills/` or `.agents/skills/` by hand; the tests fail when an adapter differs from its source.
