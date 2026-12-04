# The asdg2 folder: this repository's own skills and tools

This repository is asdg2, the project that develops ASDG. The product is the `asdg/` folder; this `asdg2/` folder holds the skills and tools a maintainer uses to work on it, and the `asdg` command developers install with the root `install.sh`.
None of it is ever shipped to a client project. Its skills all start with `asdg2-`, so they cannot be mistaken for the product's `asdg-` skills: one name for the methodology, one for the project that develops it.

```mermaid
flowchart LR
    S["asdg2/skills/<br/>one source per skill"] -- "register_skills.py" --> C[".claude/skills/<br/>adapters for Claude Code"]
    S -- "register_skills.py" --> X[".agents/skills/<br/>adapters for Codex"]
    S -. "use" .-> T["asdg2/tools/<br/>helper scripts"]
    P["asdg/<br/>the product, with nothing of asdg2 inside"]
```

*Each skill is written once and registered for both tools. Nothing here enters the product, which stands apart.*

## The skills

| Skill | When to use it | Starts by itself? |
| --- | --- | --- |
| [`asdg2-check`](skills/asdg2-check/SKILL.md) | After any change, and before saying it is done | Yes |
| [`asdg2-record-change`](skills/asdg2-record-change/SKILL.md) | When a change is finished and its tests pass | Yes |
| [`asdg2-build`](skills/asdg2-build/SKILL.md) | To get the product as a ZIP file tied to a commit | Yes |
| [`asdg2-sandbox`](skills/asdg2-sandbox/SKILL.md) | To install the product into a sample project for a first trial | Only when asked |
| [`asdg2-update-client`](skills/asdg2-update-client/SKILL.md) | To update a project that already has ASDG | Only when asked |
| [`asdg2-publish`](skills/asdg2-publish/SKILL.md) | To publish a version as a GitHub release; not yet run in this layout | Only when asked |
| [`asdg2-planner`](skills/asdg2-planner/SKILL.md) | To ask ASFG2-07 where the backlog or a sprint stands, or request a gated transition | Only when asked |
| [`asdg2-project-plan-sync`](skills/asdg2-project-plan-sync/SKILL.md) | To preview the plan against a GitHub Project and its Issues, and apply it once you approve | Only when asked |

In Claude Code type `/asdg2-check`; in Codex type `$asdg2-check`. The skills that write outside this repository never start on an agent's own initiative.

## The tools

| Tool | What it does |
| --- | --- |
| [`record_change.py`](tools/record_change.md) | Appends receipts for changed product documents, refreshes the manifest and runs the integrity check |
| [`register_skills.py`](tools/register_skills.md) | Writes the adapters for both tools from `asdg2/skills/`, or checks that they are current |
| [`asdg_command.py`](tools/asdg_command.md) | The developer's `asdg` command: `init` and `update` a chosen project from this checkout |
| [`install_command.py`](tools/install_command.md) | Run by the root `install.sh`: puts `asdg` on the PATH and records this checkout |

[`planner/`](planner/README.md) holds the ASFG2-07 Planner that the skill runs as `python3 asdg2/planner/cli.py`: advice, gated transitions, write checks and GitHub sync. Its tests are `tests/test_planner_*.py`; the live one runs only against a named test target.

## Adding or changing a skill

1. Write or edit `asdg2/skills/<name>/SKILL.md`. The name must equal its folder and start with `asdg2-`. Add `disable-model-invocation: true` to its front matter if it must run only when a person asks.
2. Register it, which rewrites the adapters:

   ```bash
   python3 asdg2/tools/register_skills.py
   ```

3. Run the workshop's tests:

   ```bash
   python3 -B -m unittest discover -s asdg2/tests
   ```

Never edit a file under `.claude/skills/` or `.agents/skills/` by hand; the tests fail when an adapter differs from its source.
