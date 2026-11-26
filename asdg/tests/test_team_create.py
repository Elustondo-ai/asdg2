"""Team create and Team members create: packaging, fixed texts, the role table and who may start chats."""
import json
from pathlib import Path
import re
import sys
import unittest

CORE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(CORE / 'scripts/lib'))
from cli_clients import claude_adapter, skill_names
from distribution_files import package_files

SKILLS = ('asdg-team-create', 'asdg-team-members-create')


def page(name):
    return (CORE / 'skills' / name / 'SKILL.md').read_text(encoding='utf-8')


class TeamCreate(unittest.TestCase):
    def test_both_skills_are_packaged_registered_and_human_only(self):
        packaged = {path.relative_to(CORE).as_posix() for path in package_files(CORE)}
        for name in SKILLS:
            for relative in (f'skills/{name}/SKILL.md', f'templates/.agents/skills/{name}/SKILL.md',
                             f'templates/.agents/skills/{name}/agents/openai.yaml'):
                self.assertIn(relative, packaged)
            self.assertIn(name, skill_names(CORE.parent))
            self.assertIn(b'disable-model-invocation: true', claude_adapter(CORE.parent, name))
            for index in ('skills/README.md', 'skills/asdg-help/SKILL.md'):
                self.assertIn(f'{name}/SKILL.md', (CORE / index).read_text(encoding='utf-8'), index)
        for relative in ('tests/test_team_create.py', 'tests/test_team_create.md'):
            self.assertIn(relative, packaged)

    def test_each_skill_is_one_short_page_that_asks_nothing(self):
        for name in SKILLS:
            text = page(name)
            self.assertLessEqual(sum(1 for line in text.splitlines() if line.strip()), 50, name)
            self.assertIn('**Ask nothing.**', text, name)
            self.assertIn('Claude desktop app only', text, name)
            self.assertEqual(text.count('```text'), 1, name)

    def test_team_create_starts_only_the_lead_and_hands_over(self):
        text = page('asdg-team-create')
        prompt = text.split('```text\n', 1)[1].split('```', 1)[0]
        self.assertIn('asdg/skills/asdg-team-members-create/SKILL.md', prompt)
        self.assertIn('word for word', prompt)
        self.assertIn('00 Governance', prompt)
        self.assertIn('asdg/skills/asdg-create-team/team_worktree.py', text)
        self.assertTrue((CORE / 'skills/asdg-create-team/team_worktree.py').is_file())
        self.assertIn('Start exactly one chat', text)

    def test_role_table_matches_focus_choices_and_the_catalogue(self):
        text = page('asdg-team-members-create')
        rows = re.findall(r'^\| `(ASDG-\d\d)` \| `(\d\d) (\w+)` \|$', text, re.MULTILINE)
        self.assertEqual(len(rows), 12)
        choices = (CORE / 'skills/asdg-focus/focus-choices.md').read_text(encoding='utf-8')
        labels = dict(re.findall(r'^\| (\d\d) [^|]+\| (\w+) \|', choices, re.MULTILINE))
        catalogue = json.loads((CORE / '00-governance/types/agent-catalog.json').read_text(encoding='utf-8'))
        stages = {agent['role_id']: agent['stage'] for agent in catalogue['agents']}
        for number, (role, stage, label) in enumerate(rows, 1):
            self.assertEqual((role, int(stage)), (f'ASDG-{number:02d}', number))
            self.assertEqual(labels[stage], label)
            self.assertEqual(stages[role], number)
        prompt = text.split('```text\n', 1)[1].split('```', 1)[0]
        self.assertIn('asdg/skills/asdg-focus/SKILL.md', prompt)
        self.assertIn('create no chat', prompt)

    def test_members_are_started_in_rounds_of_five(self):
        members = page('asdg-team-members-create')
        self.assertIn('**Work in rounds of five.**', members)
        self.assertIn('at most five', members)
        self.assertIn('needs no new authorization', members)
        self.assertIn('**If a start is refused or denied,**', members)
        self.assertNotIn('stop starting chats and try no other way', members)

    def test_only_the_human_request_authorizes_and_policy_names_both_routes(self):
        members = page('asdg-team-members-create')
        self.assertIn('Two things authorize it, and nothing else', members)
        self.assertIn('skipping', members)
        policy = (CORE / 'skills/asdg-focus/session-policy.md').read_text(encoding='utf-8')
        runtime = (CORE / '00-governance/docs/runtime-contract.md').read_text(encoding='utf-8')
        self.assertIn('asdg-team-create/SKILL.md', policy)
        self.assertIn('asdg-team-create/SKILL.md', runtime)


if __name__ == '__main__':
    unittest.main()
