"""Tests for the workshop's skill registration: one source, two thin adapters, nothing shipped."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'meta/tools'))
import register_skills

SKILL = '---\nname: {name}\ndescription: Does one thing.\n{extra}---\n\n# ASDG Meta: {name}\n\nSteps.\n'


class RegisterSkillsTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asdg-meta-register-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()

    def skill(self, name, extra=''):
        path = self.root / 'meta/skills' / name / 'SKILL.md'
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(SKILL.format(name=name, extra=extra), encoding='utf-8')

    def register(self):
        for name, text in register_skills.expected(self.root).items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text, encoding='utf-8')

    def test_each_skill_gets_an_adapter_for_both_tools_and_explicit_ones_a_policy(self):
        self.skill('asdg-meta-open')
        self.skill('asdg-meta-asked', 'disable-model-invocation: true\n')
        files = register_skills.expected(self.root)
        self.assertEqual(sorted(files), ['.agents/skills/asdg-meta-asked/SKILL.md',
                                         '.agents/skills/asdg-meta-asked/agents/openai.yaml',
                                         '.agents/skills/asdg-meta-open/SKILL.md',
                                         '.claude/skills/asdg-meta-asked/SKILL.md',
                                         '.claude/skills/asdg-meta-open/SKILL.md'])
        self.assertIn('disable-model-invocation: true', files['.claude/skills/asdg-meta-asked/SKILL.md'])
        self.assertNotIn('disable-model-invocation', files['.claude/skills/asdg-meta-open/SKILL.md'])
        self.assertIn('allow_implicit_invocation: false', files['.agents/skills/asdg-meta-asked/agents/openai.yaml'])
        for name, text in files.items():
            if name.endswith('SKILL.md'):  # The adapter's link must lead back to the one source.
                target = (self.root / name).parent / text.split('](')[1].split(')')[0]
                self.assertEqual(target.resolve(), self.root / 'meta/skills' / Path(name).parent.name / 'SKILL.md')

    def test_missing_stale_and_leftover_registrations_are_reported(self):
        self.skill('asdg-meta-open')
        self.assertEqual(len(register_skills.problems(self.root)), 2)
        self.register()
        self.assertEqual(register_skills.problems(self.root), [])
        (self.root / '.claude/skills/asdg-meta-open/SKILL.md').write_text('edited by hand\n')
        leftover = self.root / '.agents/skills/asdg-meta-removed/SKILL.md'
        leftover.parent.mkdir(parents=True)
        leftover.write_text('old\n')
        found = register_skills.problems(self.root)
        self.assertEqual(len(found), 2)
        self.assertTrue(any('out of date' in line for line in found) and any('no workshop skill' in line for line in found))

    def test_a_skill_must_be_named_for_its_folder_and_carry_the_workshop_prefix(self):
        self.skill('asdg-status')
        with self.assertRaises(ValueError):
            register_skills.expected(self.root)

    def test_this_repository_is_registered_and_ships_none_of_it(self):
        self.assertEqual(register_skills.problems(ROOT), [])
        names = [skill['name'] for skill in register_skills.skills(ROOT)]
        self.assertGreaterEqual(len(names), 4)
        shipped = json.loads((ROOT / 'asdg/metadata/package-files.json').read_text())['files']
        self.assertFalse([path for path in shipped if 'asdg-meta-' in path or path.startswith('meta/')])
        for name in names:
            text = (ROOT / 'meta/skills' / name / 'SKILL.md').read_text(encoding='utf-8')
            self.assertLessEqual(sum(bool(line.strip()) for line in text.splitlines()), 50, name)


if __name__ == '__main__':
    unittest.main()
