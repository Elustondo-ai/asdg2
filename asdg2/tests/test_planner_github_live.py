"""Live integration test: the Planner's GitHub sync against a real repository and Project.

Runs only when ASFG2_LIVE_REPOSITORY and ASFG2_LIVE_PROJECT name a test target, for example
  ASFG2_LIVE_REPOSITORY=Elustondo-ai/asdg2-sandbox ASFG2_LIVE_PROJECT=https://github.com/orgs/Elustondo-ai/projects/3
It writes real issues and Project fields there, then closes its issues and removes them from the Project.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CLI = ROOT / 'asdg2/planner/cli.py'
sys.path.insert(0, str(ROOT / 'asdg2/planner'))
import github_sync as sync  # noqa: E402
from github_live import LiveGitHub  # noqa: E402
from github_sync import GitHubWriteFailed  # noqa: E402
from store import Home  # noqa: E402

FIXTURE = ROOT / 'asdg2/tests/fixtures/sprint-006'
REPOSITORY, PROJECT = os.environ.get('ASFG2_LIVE_REPOSITORY'), os.environ.get('ASFG2_LIVE_PROJECT')
IDS = ('E-HOSTED', 'S006-REL1', 'S006-FIX', 'S006-RELOAD', 'S006-X', 'S007-SHEETS')


class Flaky:
    """Wraps the live adapter: after `after` real writes it makes the next write land and then lose its reply."""

    def __init__(self, live, after):
        self.live, self.after, self.writes = live, after, 0

    def __getattr__(self, name):
        attribute = getattr(self.live, name)
        if name not in ('create_field', 'create_issue', 'add_item', 'update_issue', 'set_field'):
            return attribute

        def write(*args):
            self.writes += 1
            result = attribute(*args)
            if self.writes == self.after + 1:
                raise GitHubWriteFailed('The connection dropped after the write (simulated around a real GitHub call).')
            return result
        return write


@unittest.skipUnless(REPOSITORY and PROJECT, 'set ASFG2_LIVE_REPOSITORY and ASFG2_LIVE_PROJECT to run against GitHub')
class LiveGitHubSync(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.run_id = 'it' + time.strftime('%m%d%H%M%S')
        cls.folder = Path(tempfile.mkdtemp(prefix='asfg2-live-'))
        shutil.copytree(FIXTURE, cls.folder / 'home')
        for name in ('plan.json', 'runtime.json'):
            path = cls.folder / 'home' / name
            path.write_text(re.sub('"(' + '|'.join(IDS) + ')"', lambda m: f'"{cls.run_id}-{m.group(1)}"', path.read_text()))
        cls.home = Home(cls.folder / 'home')
        plan = cls.home.load_plan()
        plan['github'] = {'repository': REPOSITORY, 'project_url': PROJECT}
        cls.home.write_json('plan.json', plan)
        cls.live = LiveGitHub(REPOSITORY, PROJECT)
        cls.addClassCleanup(cls.clean_up)

    @classmethod
    def clean_up(cls):
        """Close every issue this run created and take it off the Project; nothing is deleted."""
        live = LiveGitHub(REPOSITORY, PROJECT)
        snapshot = live.snapshot()
        mine = [i for i in snapshot['issues'] if f'asfg2-planner:{cls.run_id}-' in i['body']]
        query = 'mutation($input:DeleteProjectV2ItemInput!){deleteProjectV2Item(input:$input){deletedItemId}}'
        for issue in mine:
            if issue['number'] in live._items:
                live.client._graphql(query, {'input': {'projectId': snapshot['project']['id'], 'itemId': live._items[issue['number']]}})
            if issue['state'] != 'CLOSED':
                live.update_issue(issue['number'], 'state', 'CLOSED')
        shutil.rmtree(cls.folder, ignore_errors=True)

    def cli(self, *args):
        result = subprocess.run([sys.executable, '-B', str(CLI), '--home', str(self.home.root), '--repo', str(self.folder), '--json', *args],
                                capture_output=True, text=True, timeout=600)
        return result.returncode, (json.loads(result.stdout) if result.stdout.strip() else json.loads(result.stderr.strip().splitlines()[-1]))

    def mine(self):
        return {sync.MARKER_PATTERN.search(i['body']).group(1)[len(self.run_id) + 1:]: i
                for i in self.live.snapshot()['issues'] if f'asfg2-planner:{self.run_id}-' in i['body']}

    def item(self, name):
        return f'{self.run_id}-{name}'

    def test_preview_approve_apply_readback_conflicts_recovery_and_binding(self):
        code, preview = self.cli('sync', '--github', 'live')
        self.assertEqual((code, preview['status']), (0, 'preview'), preview)
        self.assertEqual(preview['target']['repository'], REPOSITORY)
        self.assertEqual(preview['target']['project']['url'], PROJECT)
        self.assertEqual(len([o for o in preview['operations'] if o['op'] == 'create_issue']), 6)
        self.assertEqual(preview['conflicts'], [])
        code, refused = self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'])
        self.assertEqual(code, 2)
        self.assertIn('explicit approval', refused['error'])
        self.assertEqual(self.mine(), {})  # Nothing was written without approval.

        code, applied = self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        self.assertEqual((code, applied['status'], applied['readback_problems'], applied['converged']), (0, 'complete', [], True), applied)
        self.assertEqual(applied['second_preview'], {'operations': 0, 'conflicts': 0})
        self.assertEqual(len(applied['links']['issues']), 6)
        self.assertTrue(all(url.startswith(f'https://github.com/{REPOSITORY}/issues/') for url in applied['links']['issues'].values()))
        board = self.mine()
        self.assertEqual(sorted(board), sorted(IDS))
        self.assertTrue(all(issue['in_project'] for issue in board.values()))
        self.assertEqual(board['S006-RELOAD']['fields']['Status'], 'Blocked')
        self.assertTrue(board['S006-RELOAD']['fields']['Blocked by'].startswith(self.item('S006-FIX')))
        self.assertEqual((board['S006-FIX']['fields']['Order'], board['S006-FIX']['fields']['Parent']), ('3', self.item('E-HOSTED')))
        self.assertIn('https://example.invalid/lifebuckets/checks/ac14-release-1', board['S006-REL1']['fields']['Evidence'])
        self.assertEqual((board['S006-REL1']['state'], board['S006-REL1']['fields']['Status']), ('OPEN', 'In progress'))
        code, again = self.cli('sync', '--github', 'live')
        self.assertEqual((again['operations'], again['conflicts'], again['converged']), ([], [], True))
        lagging, hidden = LiveGitHub(REPOSITORY, PROJECT), board['S006-X']['number']
        lagging._created.add(hidden)  # As right after this process created it.
        real = lagging.client._request
        lagging.client._request = lambda method, path, payload=None: (
            [row for row in real(method, path, payload) if row.get('number') != hidden] if '/issues?' in path else real(method, path, payload))
        self.assertIn(hidden, [i['number'] for i in lagging.snapshot()['issues']])  # A lagging issue list cannot hide it.
        verified = sync.load_state(self.home)['last_success']

        self.live.set_field(board['S006-FIX']['number'], 'Status', 'Done')  # A teammate drags it to Done.
        code, preview = self.cli('sync', '--github', 'live')
        self.assertEqual([c['kind'] for c in preview['conflicts']], ['done_without_evidence'])
        code, refused = self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        self.assertEqual(code, 2)
        self.assertIn('unresolved conflict', refused['error'])
        self.assertEqual(sync.load_state(self.home)['last_success'], verified)
        resolve = ['--resolve', f"{self.item('S006-FIX')}:Status=local"]
        code, preview = self.cli('sync', '--github', 'live', *resolve)
        code, applied = self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo', *resolve)
        self.assertEqual((applied['status'], applied['converged']), ('complete', True), applied)
        self.assertEqual(self.mine()['S006-FIX']['fields']['Status'], 'In progress')

        self.live.set_field(board['S006-X']['number'], 'Priority', 'High')  # A human decision made on the board.
        code, preview = self.cli('sync', '--github', 'live')
        self.assertEqual([(a['item'], a['field']) for a in preview['adoptions']], [(self.item('S006-X'), 'Priority')])
        self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        self.assertEqual(next(i for i in self.home.load_plan()['items'] if i['id'] == self.item('S006-X'))['priority'], 'High')

        self.edit(lambda items: (items['S006-FIX'].update(owner='08 Low-level design'), items['S006-X'].update(owner='Pablo')))
        token = sync.run_preview(self.home, self.live)['token']
        flaky = Flaky(LiveGitHub(REPOSITORY, PROJECT), after=0)
        self.assertEqual(sync.apply(self.home, flaky, token, approved_by='Pablo')['status'], 'interrupted')
        code, resumed = self.cli('sync', '--github', 'live', '--resume')
        self.assertEqual((resumed['status'], resumed['converged']), ('complete', True), resumed)
        self.assertEqual(len(self.mine()), 6)  # The write whose reply was lost was read back, not repeated.

        self.edit(lambda items: items['S006-X'].update(owner='09 Build and Test'))
        token = sync.run_preview(self.home, self.live)['token']
        self.assertEqual(sync.apply(self.home, Flaky(LiveGitHub(REPOSITORY, PROJECT), after=0), token, approved_by='Pablo')['status'], 'interrupted')
        elsewhere = Flaky(LiveGitHub(REPOSITORY, 'https://github.com/orgs/Elustondo-ai/projects/999'), after=99)
        stopped = sync.resume(self.home, elsewhere)
        self.assertEqual((stopped['status'], elsewhere.writes), ('stale', 0))
        self.assertIn('GitHub target', stopped['message'])
        self.edit(lambda items: items['S006-FIX'].update(owner='09 Build and Test'))
        counting = Flaky(LiveGitHub(REPOSITORY, PROJECT), after=99)
        stopped = sync.resume(self.home, counting)
        self.assertEqual((stopped['status'], counting.writes), ('stale', 0))
        self.assertIn('the plan (revision', stopped['message'])
        self.assertEqual(sync.abandon(self.home)['status'], 'abandoned')
        code, preview = self.cli('sync', '--github', 'live')
        code, applied = self.cli('sync', '--github', 'live', '--apply', '--plan', preview['token'], '--approved-by', 'Pablo')
        self.assertEqual((applied['status'], applied['converged'], len(self.mine())), ('complete', True, 6), applied)
        code, final = self.cli('sync', '--github', 'live')
        self.assertEqual((final['operations'], final['conflicts']), ([], []))

    def edit(self, change):
        plan = self.home.load_plan()
        change({i['id'][len(self.run_id) + 1:]: i for i in plan['items']})
        self.home.write_json('plan.json', plan)


if __name__ == '__main__':
    unittest.main()
