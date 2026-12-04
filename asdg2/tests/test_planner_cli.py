"""End to end through the Planner's normal entry point, replaying the Sprint 006 fixture, plus entry-point agreement."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / 'asdg2/planner/cli.py'
sys.path.insert(0, str(ROOT / 'asdg2/planner'))
import lifecycle  # noqa: E402
from github_fixture import new_board  # noqa: E402
from store import Home  # noqa: E402

FIXTURE = ROOT / 'asdg2/tests/fixtures/sprint-006'
GIT = ['git', '-c', 'user.name=Planner Test', '-c', 'user.email=planner@example.invalid']


class Sprint006Walkthrough(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asfg2-cli-')
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name).resolve()
        self.repo = self.folder / 'client'
        shutil.copytree(FIXTURE, self.repo / 'planning')
        subprocess.run(['git', 'init', '-q', '-b', 'sprint-007', str(self.repo)], check=True)
        subprocess.run([*GIT, '-C', str(self.repo), 'commit', '-q', '--allow-empty', '-m', 'start'], check=True)
        self.home = self.repo / 'planning'
        self.board = self.folder / 'board.json'
        self.board.write_text(json.dumps(new_board('example-owner/lifebuckets-fixture', 'https://github.com/users/example-owner/projects/6')))
        self.env = dict(os.environ, ASFG2_PLANNER_NOW='2026-12-02T12:00:00+00:00')
        self.env.pop('ASFG2_PLANNER_FAULT', None)
        self.env.pop('ASFG2_WORK_ITEM', None)

    def planner(self, *args, env=None, stdin=''):
        return subprocess.run([sys.executable, '-B', str(CLI), '--home', str(self.home), '--repo', str(self.repo), *args],
                              capture_output=True, text=True, env=dict(self.env, **(env or {})), input=stdin, timeout=60)

    def json(self, *args, **kwargs):
        return json.loads(self.planner('--json', *args, **kwargs).stdout)

    def plan_bytes(self):
        return (self.home / 'plan.json').read_bytes()

    def test_sprint_006_advice_blocked_close_carry_forward_retry_and_github(self):
        advice = self.planner('status')
        self.assertEqual(advice.returncode, 0, advice.stderr)
        self.assertIn('Phase: active', advice.stdout)
        self.assertIn('S006-RELOAD [in_progress] owner 09 Build and Test: AC19 unverified BLOCKED by S006-FIX', advice.stdout)
        self.assertIn('NEXT ACTION: Save the review page', advice.stdout)
        self.assertEqual(self.planner('transition', 'review', '--sprint', '006', '--revision', 'r2def45').returncode, 0)
        advice = self.planner('status').stdout
        self.assertIn('NEXT ACTION: Run the remaining hosted checks for AC15 against release-1. — owner: 10 Review and Release', advice)
        self.assertIn('Deploy release-2 (the tested screen fixes at r2def45)', advice)
        self.assertIn('[team judgment] S006-X', advice)
        before = self.plan_bytes()
        closing = ['transition', 'close', '--sprint', '006', '--actor', 'Pablo']
        refused = self.planner(*closing, '--outcome', 'completed', '--statement', 'Close it as completed.')
        self.assertEqual(refused.returncode, 3)
        self.assertIn('REFUSED: close:completed for sprint 006\nState unchanged: in_review.', refused.stdout)
        self.assertIn('HOSTED_CHECK_PENDING: AC16 is unverified: its hosted check needs release-2', refused.stdout)
        self.assertEqual(self.plan_bytes(), before)
        unfinished = [*closing, '--outcome', 'unfinished', '--statement', 'Close 006 unfinished and carry the rest forward.']
        crashed = self.planner(*unfinished, env={'ASFG2_PLANNER_FAULT': 'after-receipt'})
        self.assertEqual(crashed.returncode, 4)
        self.assertTrue(json.loads((self.home / 'runtime.json').read_text())['active'])
        retried = self.planner(*unfinished)
        self.assertEqual(retried.returncode, 0, retried.stderr)
        self.assertIn('carried forward: S006-FIX → 09 Build and Test (open: AC16, AC17, AC18)', retried.stdout)
        self.assertIn('retried', retried.stdout)
        self.assertIn('ALREADY CLOSED', self.planner(*unfinished).stdout)
        self.assertEqual(sorted(p.name for p in (self.home / 'receipts').iterdir()), ['sprint-006-closeout.json'])
        preview = self.json('sync', '--github', f'fixture:{self.board}')
        self.assertIn('Planning files checked in', self.planner('sync', '--github', f'fixture:{self.board}').stdout)
        unapproved = self.planner('sync', '--github', f'fixture:{self.board}', '--apply', '--plan', preview['token'])
        self.assertEqual(unapproved.returncode, 2)
        applied = self.planner('sync', '--github', f'fixture:{self.board}', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        self.assertEqual(applied.returncode, 0, applied.stderr)
        self.assertIn('Readback problems: 0. Second preview: 0 operation(s), 0 conflict(s). Converged: yes.', applied.stdout)
        body = next(i['body'] for i in json.loads(self.board.read_text())['issues'] if 'asfg2-planner:S006-FIX' in i['body'])
        self.assertIn('Carried forward from sprint 006', body)
        links = self.json('links')
        self.assertEqual(links['project'], 'https://github.com/users/example-owner/projects/6')
        self.assertEqual([v['name'] for v in links['suggested_views']], ['Product backlog', 'Current sprint', 'Blocked or unfinished'])
        self.assertEqual(len(links['issues']), 6)

    def test_every_entry_point_gives_the_same_refusal(self):
        api = lambda *a: [f['code'] for f in lifecycle.check(Home(self.home).load_plan(), *a)['findings']]  # noqa: E731
        start = self.json('transition', 'start', '--sprint', '007', '--actor', 'Pablo')
        self.assertEqual([f['code'] for f in start['findings']],
                         api('007', 'start', {'actor': 'Pablo'}, {'preflight': {'branch': 'sprint-007', 'dirty': []},
                                                                  'runtime': Home(self.home).load_runtime()}))
        self.assertIn('GOAL_MISSING', [f['code'] for f in start['findings']])
        write = self.json('check-write', '--path', 'app/screens/home.tsx')
        event = json.dumps({'tool_name': 'Edit', 'tool_input': {'file_path': str(self.repo / 'app/screens/home.tsx')}})
        hook = self.planner('hook', stdin=event)
        self.assertEqual((hook.returncode, hook.stdout), (2, ''))
        self.assertIn('WORK_ITEM_MISSING', hook.stderr)
        self.assertEqual([f['code'] for f in write['findings']], ['WORK_ITEM_MISSING'])
        self.assertEqual(self.planner('hook', stdin=event, env={'ASFG2_WORK_ITEM': 'S006-FIX'}).returncode, 0)
        self.assertEqual(self.planner('check-write', '--path', 'app/screens/home.tsx', '--item', 'S006-FIX').returncode, 0)
        dirty = self.repo / 'stray.txt'
        dirty.write_text('uncommitted\n')
        self.assertIn('PREFLIGHT_DIRTY', [f['code'] for f in self.json('transition', 'start', '--sprint', '007', '--actor', 'Pablo')['findings']])
        self.assertIn('No GitHub target is recorded', self.planner('sync', '--github', 'live').stderr)
        self.assertIn('must be a URL', self.planner('sync-target', '--repository', 'a/b', '--project', 'https://example.com/x').stderr)
        recorded = self.planner('sync-target', '--repository', 'example-owner/sandbox', '--project', 'https://github.com/orgs/example-owner/projects/9')
        self.assertIn('GitHub target recorded', recorded.stdout)
        self.assertIn('--replace', self.planner('sync-target', '--repository', 'example-owner/other', '--project', 'https://github.com/orgs/example-owner/projects/9').stderr)

    def test_changing_the_target_sets_the_old_sync_state_aside(self):
        self.planner('sync-target', '--repository', 'example-owner/sandbox', '--project', 'https://github.com/orgs/example-owner/projects/9')
        preview = self.json('sync', '--github', f'fixture:{self.board}')
        self.planner('sync', '--github', f'fixture:{self.board}', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        moved = self.planner('sync-target', '--repository', 'example-owner/real', '--project', 'https://github.com/orgs/example-owner/projects/10', '--replace')
        self.assertIn('sync state was set aside', moved.stdout)
        state = json.loads((self.home / 'sync-state.json').read_text())
        self.assertEqual((state['items'], state['last_success'], len(state['previous_targets'])), ({}, None, 1))
        self.assertEqual(len(state['previous_targets'][0]['items']), 6)
        fresh = self.folder / 'fresh.json'
        fresh.write_text(json.dumps(new_board('example-owner/real', 'https://github.com/orgs/example-owner/projects/10')))
        again = self.json('sync', '--github', f'fixture:{fresh}')
        self.assertEqual(again['conflicts'], [])  # No false "missing issue" conflicts from the old target.
        self.assertEqual(len([o for o in again['operations'] if o['op'] == 'create_issue']), 6)

    def test_the_workshop_backlog_through_the_entry_point_changes_nothing(self):
        before = {p: p.read_bytes() for p in (ROOT / 'docs/planning/planner').rglob('*') if p.is_file()}
        result = subprocess.run([sys.executable, '-B', str(CLI), 'status'], capture_output=True, text=True, env=self.env, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('ASFG2-07 Planner · asdg2 workshop', result.stdout)
        self.assertIn('NEXT ACTION: Decide the backlog order', result.stdout)
        self.assertEqual({p: p.read_bytes() for p in (ROOT / 'docs/planning/planner').rglob('*') if p.is_file()}, before)

    def test_skill_and_registrations_route_to_the_same_entry_point(self):
        skill = (ROOT / 'asdg2/skills/asdg2-planner/SKILL.md').read_text()
        for command in ('status', 'backlog', 'transition close', 'approve', 'evidence', 'check-write', '/asdg2-project-plan-sync'):
            self.assertIn(command, skill)
        self.assertIn('python3 asdg2/planner/cli.py', skill)
        sync = (ROOT / 'asdg2/skills/asdg2-project-plan-sync/SKILL.md').read_text()
        for command in ('sync-target', 'sync --github live', '--apply --plan <token> --approved-by', '--resume', '--abandon', 'apply <token>'):
            self.assertIn(command, sync)
        self.assertIn('disable-model-invocation: true', sync)  # Only a person starts it.
        contract = (ROOT / 'asdg2/agents/asfg2-planner.md').read_text()
        self.assertIn('../planner/README.md', contract)
        for registration in ('.claude/agents/asfg2-planner.md', '.codex/agents/asfg2_planner.toml'):
            self.assertIn('asdg2/agents/asfg2-planner.md', (ROOT / registration).read_text())


if __name__ == '__main__':
    unittest.main()
