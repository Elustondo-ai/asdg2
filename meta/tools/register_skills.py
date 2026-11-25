"""Register the workshop's skills for Claude Code and Codex as thin adapters of meta/skills."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = 'meta/skills'
PREFIX = 'asdg-meta-'
EXPLICIT = 'disable-model-invocation'


def read_skill(path: Path) -> dict:
    """Name, description, title and explicit-only flag from one canonical SKILL.md."""
    text = path.read_text(encoding='utf-8')
    if not text.startswith('---\n') or '\n---\n' not in text[4:]:
        raise ValueError(f'{path}: missing front matter')
    front, body = text[4:].split('\n---\n', 1)
    fields = dict(line.split(': ', 1) for line in front.splitlines() if ': ' in line)
    title = next((line[2:].strip() for line in body.splitlines() if line.startswith('# ')), '')
    name, description = fields.get('name', ''), fields.get('description', '')
    if name != path.parent.name or not name.startswith(PREFIX) or not description or not title:
        raise ValueError(f'{path}: name must equal its folder and start with {PREFIX}; description and title are required')
    return {'name': name, 'description': description, 'title': title, 'explicit': fields.get(EXPLICIT) == 'true'}


def skills(root: Path) -> list[dict]:
    return [read_skill(path) for path in sorted((root / SOURCE).glob('*/SKILL.md'))]


def adapter(skill: dict, *, claude: bool) -> str:
    front = [f"name: {skill['name']}", f"description: {skill['description']}"]
    if claude and skill['explicit']:
        front.append(EXPLICIT + ': true')
    return ('---\n' + '\n'.join(front) + '\n---\n\n'
            f"# {skill['title']} (workshop adapter)\n\n"
            f"Read and follow [the workshop skill](../../../{SOURCE}/{skill['name']}/SKILL.md).\n"
            'Resolve that link from this file\'s directory. This skill belongs to the ASDG workshop, not to the product in `asdg/`.\n'
            'If the source cannot be read, stop and report the gap; do not invent another workflow.\n')


def codex_policy(skill: dict) -> str:
    return ('interface:\n'
            f"  display_name: \"{skill['title']}\"\n"
            f"  default_prompt: \"Use ${skill['name']}.\"\n"
            'policy:\n'
            '  allow_implicit_invocation: false\n')


def expected(root: Path) -> dict[str, str]:
    """Every registration file that should exist, with its exact text."""
    files = {}
    for skill in skills(root):
        files[f".claude/skills/{skill['name']}/SKILL.md"] = adapter(skill, claude=True)
        files[f".agents/skills/{skill['name']}/SKILL.md"] = adapter(skill, claude=False)
        if skill['explicit']:
            files[f".agents/skills/{skill['name']}/agents/openai.yaml"] = codex_policy(skill)
    return files


def problems(root: Path) -> list[str]:
    """Registration files that are missing, stale, or left over from a removed skill."""
    files = expected(root)
    found = [name + ': missing or out of date' for name, text in files.items()
             if not (root / name).is_file() or (root / name).read_text(encoding='utf-8') != text]
    for folder in ('.claude/skills', '.agents/skills'):
        for path in sorted((root / folder).glob(PREFIX + '*/**/*')):
            if path.is_file() and path.relative_to(root).as_posix() not in files:
                found.append(path.relative_to(root).as_posix() + ': no workshop skill behind it')
    return found


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='report differences and write nothing')
    args = parser.parse_args(argv)
    if not args.check:
        for name, text in expected(ROOT).items():
            path = ROOT / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
    found = problems(ROOT)
    for line in found:
        print(line)
    print(f'{len(skills(ROOT))} workshop skill(s); ' + ('registration is current.' if not found else f'{len(found)} problem(s).'))
    return 1 if found else 0


if __name__ == '__main__':
    raise SystemExit(main())
