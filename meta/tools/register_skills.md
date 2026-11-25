# Register the workshop's skills

[Source: register_skills.py](register_skills.py) turns each skill in `meta/skills/` into thin adapters that Claude Code and Codex discover. See [the overview](../README.md) for the picture.

| Collaborator | What it supplies or receives |
| --- | --- |
| `meta/skills/<name>/SKILL.md` | The one source: name, description, title and whether it runs only when asked |
| `.claude/skills/<name>/SKILL.md` | Adapter for Claude Code, with `disable-model-invocation: true` when asked-only |
| `.agents/skills/<name>/SKILL.md` | Adapter for Codex, plus `agents/openai.yaml` when asked-only |

## Interface

`python3 meta/tools/register_skills.py [--check]`

- `skills(root)` reads every canonical skill. A skill whose name differs from its folder, lacks the `asdg-meta-` prefix, or has no description or title raises `ValueError`.
- `expected(root)` returns every registration file with its exact text.
- `problems(root)` lists adapters that are missing, out of date, or left over from a removed skill.
- `main()` writes the adapters unless `--check` is given, prints any problem and returns 1 when one remains.

## Effects and failures

Without `--check` it creates or overwrites files under `.claude/skills/` and `.agents/skills/` only. It never deletes a leftover adapter; it reports it for a person to remove.
Each adapter is a link back to the source, so the skill text exists once. Whether a tool shows the skill in a new session is not something this script can verify.
Tests are described in [the test companion](../tests/test_register_skills.md).
