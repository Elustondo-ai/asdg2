"""The step program behind Team members create: one action at a time, checked, within the app's limits."""
import contextlib
import io
import json
from pathlib import Path
import re
import sys
import tempfile
import unittest

CORE = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(CORE / 'scripts/lib'))
sys.path.insert(0, str(CORE / 'skills/asdg-team-members-create'))
import cli_project
import team_members as tm


class Lead:
    """Play the lead chat against a pretend app that follows the two observed limits."""

    def __init__(self, test, team=2, nickname='Sandbox', deny=(), limit=tm.LIMIT, see=True):
        self.temp = tempfile.TemporaryDirectory()
        test.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.have, self.working, self.since, self.log = [], 0, 0, []
        self.deny, self.limit, self.see = set(deny), limit, see
        self.state = tm.new_state(nickname, team, self.root)
        self.action = tm.begin(self.state, self.have)

    def run(self, steps=80):
        for _ in range(steps):
            action = self.action
            kind, title = action['action'], action.get('title')
            self.log.append((kind, title))
            if kind == 'done':
                return self
            if kind == 'wait':
                self.working = 0
                self.action = tm.woke(self.state, self.have)
            elif kind == 'card':
                self.action = tm.result(self.state, 'carded', self.have)
            elif title in self.deny:
                self.deny.discard(title)
                self.action = tm.result(self.state, 'denied', self.have)
            elif self.since >= self.limit or self.working >= tm.BATCH:
                self.action = tm.result(self.state, 'refused', self.have)
            else:
                self.since += 1
                self.working += 1
                if self.see:
                    self.have.append(title)
                self.action = tm.result(self.state, 'started', self.have)
        raise AssertionError('the loop did not finish')

    def human(self):
        self.since = self.working = 0
        self.action = tm.begin(self.state, self.have)
        return self.run()

    def kinds(self, kind):
        return [title for step, title in self.log if step == kind]


class TeamMembers(unittest.TestCase):
    def test_one_command_starts_ten_one_at_a_time_then_leaves_two_cards(self):
        lead = Lead(self).run()
        self.assertEqual(lead.kinds('start'), [m['title'] for m in lead.state['members'][:10]])
        self.assertEqual(lead.kinds('card'), ['11 Operations 2', '12 Observability 2'])
        self.assertEqual([kind for kind, _ in lead.log].count('wait'), 1)
        self.assertEqual(lead.log[5][0], 'wait')
        self.assertIn('10 of 12', lead.action['report'])
        self.assertEqual(len(lead.have), 10)

    def test_a_denied_start_is_never_retried_and_becomes_the_last_card(self):
        lead = Lead(self, deny=['01 Context 2']).run()
        self.assertEqual(lead.kinds('start').count('01 Context 2'), 1)
        self.assertEqual(lead.kinds('card'), ['12 Observability 2', '01 Context 2'])
        self.assertIn("permission check", lead.action['report'])

    def test_two_denials_in_a_row_turn_the_rest_into_cards(self):
        lead = Lead(self, deny=['01 Context 2', '02 Purpose 2']).run()
        self.assertEqual(lead.kinds('start'), ['01 Context 2', '02 Purpose 2'])
        self.assertEqual(len(lead.kinds('card')), 12)

    def test_a_refusal_means_wait_while_chats_work_and_cards_once_none_do(self):
        early = Lead(self, limit=3).run()
        self.assertEqual([kind for kind, _ in early.log[:5]], ['start', 'start', 'start', 'start', 'wait'])
        self.assertEqual(early.log[5:7], [('start', '04 EvalStrategy 2'), ('card', '04 EvalStrategy 2')])
        self.assertEqual(len(early.kinds('card')), 9)
        self.assertEqual(len(early.have), 3)

    def test_typing_the_command_again_starts_only_what_is_missing(self):
        lead = Lead(self).run()
        lead.log.clear()
        lead.human()
        self.assertEqual(lead.kinds('start'), ['11 Operations 2', '12 Observability 2'])
        self.assertEqual(lead.kinds('card'), [])
        self.assertIn('12 of 12', lead.action['report'])

    def test_a_start_counts_only_when_its_chat_is_in_the_list(self):
        lead = Lead(self, see=False).run()
        self.assertIn('0 of 12', lead.action['report'])
        self.assertIn('not seen', lead.action['report'])
        seen = tm.woke(lead.state, [m['title'] for m in lead.state['members']])
        self.assertIn('12 of 12', seen['report'])

    def test_an_unreported_start_is_settled_from_the_list_not_repeated_blindly(self):
        lead = Lead(self)
        first = lead.action['title']
        self.assertEqual(tm.woke(lead.state, [])['title'], first)
        self.assertEqual(tm.woke(lead.state, [first])['title'], '02 Purpose 2')
        with self.assertRaises(tm.Problem):
            tm.result(tm.new_state('X', 1, lead.root), 'started', [])

    def test_titles_names_and_arguments_are_fixed_by_the_program(self):
        one = tm.new_state('Alice', 1, '/tmp/alice')
        two = tm.new_state('Alice', 2, '/tmp/alice/.claude/worktrees/main-2')
        self.assertEqual((one['members'][5]['title'], one['members'][5]['name']), ('06 POC', 'asdg-06-poc'))
        self.assertEqual((two['members'][3]['title'], two['members'][3]['name']), ('04 EvalStrategy 2', 'asdg-04-evalstrategy-2'))
        for member in one['members'] + two['members'] + tm.new_state('A', 12, '/x')['members']:
            self.assertRegex(member['name'], r'^[a-z0-9-]{1,24}$')
        arguments = tm.begin(two, [])['arguments']
        self.assertEqual((arguments['initiation'], arguments['context'], arguments['use_worktree']), ('user_asked', 'fresh', False))
        self.assertNotIn('cwd', arguments)
        for text in ('asdg/skills/asdg-focus/SKILL.md', 'ASDG-01', '`01 Context 2`', 'team 2', 'create no chat', 'main-2'):
            self.assertIn(text, arguments['prompt'])
        card = tm.card(two, two['members'][0])['arguments']
        self.assertEqual(card['initiation'], 'own_initiative')

    def test_role_table_matches_focus_choices_and_the_catalogue(self):
        choices = (CORE / 'skills/asdg-focus/focus-choices.md').read_text(encoding='utf-8')
        labels = dict(re.findall(r'^\| (\d\d) [^|]+\| (\w+) \|', choices, re.MULTILINE))
        catalogue = json.loads((CORE / '00-governance/types/agent-catalog.json').read_text(encoding='utf-8'))
        stages = {agent['role_id']: agent['stage'] for agent in catalogue['agents']}
        self.assertEqual(len(tm.ROLES), 12)
        for number, (role, label) in enumerate(tm.ROLES, 1):
            self.assertEqual((role, stages[role]), ('ASDG-%02d' % number, number))
            self.assertEqual(labels['%02d' % number], label)
        self.assertEqual((tm.BATCH, tm.LIMIT), (5, 10))

    def test_command_line_keeps_progress_in_the_ignored_cache_and_prints_one_action(self):
        with tempfile.TemporaryDirectory() as folder:
            def call(*args):
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    code = tm.main([*args, '--root', folder])
                return code, out.getvalue(), err.getvalue()

            code, out, _ = call('begin', '--nickname', 'Sandbox', '--team', '1')
            self.assertEqual(code, 0)
            self.assertEqual(out.count('ACTION: '), 1)
            self.assertIn('ACTION: start', out)
            self.assertIn('"title": "01 Context"', out)
            self.assertIn('team_members.py result', out)
            self.assertTrue((Path(folder) / '.asdg/cache/team-members.json').is_file())
            code, out, _ = call('result', 'started', '--have', '01 Context')
            self.assertEqual(code, 0)
            self.assertIn('"title": "02 Purpose"', out)
            code, out, _ = call('status')
            self.assertIn('1 of 12', out)
            code, _, err = call('result', 'bogus')
            self.assertEqual(code, 2)
        with tempfile.TemporaryDirectory() as folder:
            out, err = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                code = tm.main(['woke', '--root', folder])
            self.assertEqual(code, 2)
            self.assertIn('BLOCKED', err.getvalue())
        self.assertIn('/.asdg/cache/', cli_project.IGNORE)


if __name__ == '__main__':
    unittest.main()
