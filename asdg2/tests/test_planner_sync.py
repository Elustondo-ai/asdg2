"""Tests for the Planner's GitHub Project and Issues sync against the simulated GitHub fixture. No network is used."""
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'asdg2/planner'))
import github_sync as sync  # noqa: E402
from github_fixture import FixtureGitHub, new_board  # noqa: E402
from store import Home, PlannerError  # noqa: E402

FIXTURE = ROOT / 'asdg2/tests/fixtures/sprint-006'
URL = 'https://github.com/users/example-owner/projects/6'


class SyncCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asfg2-sync-')
        self.addCleanup(temporary.cleanup)
        folder = Path(temporary.name)
        shutil.copytree(FIXTURE, folder / 'home')
        (folder / 'board.json').write_text(json.dumps(new_board('example-owner/lifebuckets-fixture', URL, project=False)))
        self.home, self.api, self.board = Home(folder / 'home'), FixtureGitHub(folder / 'board.json'), folder / 'board.json'
        patcher = mock.patch.dict(os.environ, {'ASFG2_PLANNER_NOW': '2026-12-02T12:00:00+00:00'})
        patcher.start()
        self.addCleanup(patcher.stop)

    def sync(self, resolutions=None):
        preview = sync.run_preview(self.home, self.api, resolutions)
        return preview, sync.apply(self.home, self.api, preview['token'], resolutions, approved_by='Pablo')

    def number(self, name):
        return sync.load_state(self.home)['items'][name]['issue']

    def edit_plan(self, change):
        plan = self.home.load_plan()
        change({i['id']: i for i in plan['items']})
        self.home.write_json('plan.json', plan)

    def marked(self):
        return [sync.MARKER_PATTERN.search(issue['body']).group(1) for issue in self.api.snapshot()['issues']]


class FirstSyncTests(SyncCase):
    def test_first_sync_creates_project_fields_and_one_issue_per_item_then_converges(self):
        preview, result = self.sync()
        self.assertEqual(preview['operations'][0], {'op': 'create_project'})
        self.assertEqual((result['status'], result['readback_problems'], result['converged']), ('complete', [], True))
        self.assertEqual(result['second_preview'], {'operations': 0, 'conflicts': 0})
        self.assertEqual(sorted(self.marked()), sorted(i['id'] for i in self.home.load_plan()['items']))
        issues = {sync.MARKER_PATTERN.search(i['body']).group(1): i for i in self.api.snapshot()['issues']}
        self.assertEqual((issues['S006-RELOAD']['fields']['Status'], issues['S006-RELOAD']['fields']['Blocked by'][:8]), ('Blocked', 'S006-FIX'))
        self.assertEqual((issues['S006-REL1']['state'], issues['S006-REL1']['fields']['Status']), ('OPEN', 'In progress'))  # Fails its DoD.
        self.assertEqual(issues['S006-FIX']['fields']['Parent'], 'E-HOSTED')
        self.assertIn('https://example.invalid/lifebuckets/checks/ac14-release-1', issues['S006-REL1']['fields']['Evidence'])
        links = result['links']
        self.assertEqual(links['project'], URL)
        self.assertEqual(links['views'], [])  # The fixture Project has no saved views; a live one lists them.
        self.assertIn('Plan Sprint 006', [v['setup'] for v in links['suggested_views'] if v['name'] == 'Current sprint'][0])
        self.assertEqual(len(links['issues']), 6)
        self.assertEqual(sync.run_preview(self.home, self.api)['operations'], [])


class BoardEditTests(SyncCase):
    def test_board_done_without_evidence_stays_a_visible_conflict_until_resolved(self):
        self.sync()
        self.api.external_edit(self.number('S006-FIX'), 'Status', 'Done')
        preview = sync.run_preview(self.home, self.api)
        conflict = preview['conflicts'][0]
        self.assertEqual((conflict['kind'], conflict['resolve']), ('done_without_evidence', ['local']))
        self.assertIn('AC16', conflict['message'])
        self.assertEqual(sync.run_preview(self.home, self.api, {'S006-FIX:Status': 'remote'})['conflicts'][0]['kind'], 'done_without_evidence')
        self.assertFalse(preview['ready_to_apply'] or preview['converged'])
        before = (self.board.read_text(), (self.home.root / 'plan.json').read_text(), sync.load_state(self.home)['last_success'])
        with self.assertRaisesRegex(PlannerError, 'unresolved conflict'):
            sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')
        self.assertEqual((self.board.read_text(), (self.home.root / 'plan.json').read_text(), sync.load_state(self.home)['last_success']), before)
        _, result = self.sync({'S006-FIX:Status': 'local'})
        self.assertEqual(self.api.snapshot()['issues'][self.number('S006-FIX') - 1]['fields']['Status'], 'In progress')
        self.assertEqual(result['second_preview'], {'operations': 0, 'conflicts': 0})

    def test_board_done_with_complete_evidence_is_accepted_through_the_same_gate(self):
        self.edit_plan(lambda items: items['S006-X'].update(
            criteria=[dict(items['S006-X']['criteria'][0], status='pass', evidence=[{'link': 'https://example.invalid/x1', 'owner': '09 Build and Test'}])],
            dod={k: [{'link': 'https://example.invalid/' + k, 'owner': '09 Build and Test'}] for k in ('tests', 'docs')}))
        self.sync()
        self.api.external_edit(self.number('S006-X'), 'Status', 'Done')
        preview, result = self.sync()
        self.assertEqual(preview['adoptions'], [{'item': 'S006-X', 'field': 'Status', 'value': 'Done', 'by': 'GitHub board'}])
        plan = self.home.load_plan()
        self.assertEqual(next(i for i in plan['items'] if i['id'] == 'S006-X')['status'], 'done')
        self.assertEqual(plan['board_changes'][0]['field'], 'Status')
        self.assertEqual(self.api.snapshot()['issues'][self.number('S006-X') - 1]['state'], 'CLOSED')
        self.assertTrue(result['converged'])

    def test_human_board_decisions_are_adopted_and_concurrent_edits_conflict(self):
        self.sync()
        self.api.external_edit(self.number('S006-RELOAD'), 'Priority', 'High')
        self.api.external_edit(self.number('S006-FIX'), 'title', 'Screen fixes (edited on GitHub)')
        self.edit_plan(lambda items: (items['S006-FIX'].update(title='Screen fixes (edited in the plan)'), items['S006-X'].update(owner='Pablo')))
        preview = sync.run_preview(self.home, self.api)
        self.assertEqual([(a['item'], a['field']) for a in preview['adoptions']], [('S006-RELOAD', 'Priority')])
        self.assertEqual([(c['item'], c['field'], c['kind']) for c in preview['conflicts']], [('S006-FIX', 'title', 'concurrent_edit')])
        self.assertIn({'op': 'set_field', 'item': 'S006-X', 'field': 'Owner', 'value': 'Pablo', 'before': '09 Build and Test'}, preview['operations'])
        with self.assertRaises(PlannerError):  # The conflict holds back the whole apply, adoptions included.
            sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')
        _, result = self.sync({'S006-FIX:title': 'remote'})
        self.assertEqual(next(i for i in self.home.load_plan()['items'] if i['id'] == 'S006-RELOAD')['priority'], 'High')
        self.assertEqual(next(i for i in self.home.load_plan()['items'] if i['id'] == 'S006-FIX')['title'], 'Screen fixes (edited on GitHub)')
        self.assertEqual(result['second_preview'], {'operations': 0, 'conflicts': 0})


class RecoveryTests(SyncCase):
    def test_an_interrupted_sync_resumes_without_duplicates(self):
        self.api.configure(faults=[{'op': 'create_issue', 'skip': 2, 'mode': 'after', 'times': 1},
                                   {'op': 'add_item', 'skip': 4, 'mode': 'before', 'times': 1}])
        preview = sync.run_preview(self.home, self.api)
        first = sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')
        self.assertEqual((first['status'], first['pending']['op']), ('interrupted', 'create_issue'))
        self.assertEqual(sync.run_preview(self.home, self.api)['status'], 'interrupted')
        with self.assertRaises(PlannerError):
            sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')
        second = sync.resume(self.home, self.api)
        self.assertEqual((second['status'], second['pending']['op']), ('interrupted', 'add_item'))
        final = sync.resume(self.home, self.api)
        self.assertEqual((final['status'], final['readback_problems'], final['converged']), ('complete', [], True))
        self.assertEqual(len(self.marked()), len(set(self.marked())))
        calls = json.loads(self.board.read_text())['calls']
        self.assertEqual(calls.count('create_issue'), 6)  # The lost reply was read back, not retried blindly.

    def test_a_board_change_during_an_interruption_stops_the_resume(self):
        self.sync()
        self.edit_plan(lambda items: (items['S006-X'].update(priority='Medium'), items['S006-FIX'].update(priority='Top')))
        self.api.configure(faults=[{'op': 'set_field', 'mode': 'before', 'times': 1}])
        preview = sync.run_preview(self.home, self.api)
        self.assertEqual(sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')['status'], 'interrupted')
        self.api.external_edit(self.number('S006-FIX'), 'Priority', 'Changed by a teammate')
        stopped = sync.resume(self.home, self.api)
        self.assertEqual(stopped['status'], 'conflict')
        self.assertEqual(self.api.snapshot()['issues'][self.number('S006-FIX') - 1]['fields']['Priority'], 'Changed by a teammate')
        sync.abandon(self.home)
        fresh = sync.run_preview(self.home, self.api)
        self.assertEqual([(c['item'], c['kind']) for c in fresh['conflicts']], [('S006-FIX', 'concurrent_edit')])

    def test_a_conflict_during_apply_never_counts_as_success_and_keeps_the_last_verified_sync(self):
        self.sync()
        verified = sync.load_state(self.home)['last_success']
        self.edit_plan(lambda items: (items['S006-FIX'].update(priority='Top'), items['S006-X'].update(priority='Medium')))
        self.api.configure(faults=[{'op': 'set_field', 'skip': 1, 'mode': 'before', 'times': 1}])
        preview = sync.run_preview(self.home, self.api)
        self.assertEqual(sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')['status'], 'interrupted')
        self.api.external_edit(self.number('S006-FIX'), 'Priority', 'Changed by a teammate')  # A field this sync already wrote.
        with mock.patch.dict(os.environ, {'ASFG2_PLANNER_NOW': '2026-12-03T09:00:00+00:00'}):
            result = sync.resume(self.home, self.api)
        self.assertEqual((result['status'], result['converged']), ('conflict', False))
        self.assertEqual([(c['item'], c['kind']) for c in result['conflicts']], [('S006-FIX', 'concurrent_edit')])
        self.assertEqual((result['last_successful_sync'], sync.load_state(self.home)['last_success']), (verified, verified))
        self.assertFalse(sync.run_preview(self.home, self.api)['converged'])

    def test_resume_stops_before_replaying_when_the_plan_or_the_target_changed(self):
        self.sync()
        self.edit_plan(lambda items: (items['S006-FIX'].update(priority='Top'), items['S006-X'].update(priority='Medium')))
        self.api.configure(faults=[{'op': 'set_field', 'mode': 'before', 'times': 1}])
        preview = sync.run_preview(self.home, self.api)
        self.assertEqual(sync.apply(self.home, self.api, preview['token'], approved_by='Pablo')['status'], 'interrupted')
        other = self.board.parent / 'other.json'
        other.write_text(json.dumps(new_board('example-owner/lifebuckets-fixture', 'https://github.com/users/example-owner/projects/7')))
        calls = len(json.loads(self.board.read_text())['calls'])
        stopped = sync.resume(self.home, FixtureGitHub(other))
        self.assertEqual(stopped['status'], 'stale')
        self.assertIn('GitHub target', stopped['message'])
        self.edit_plan(lambda items: items['S006-X'].update(owner='Pablo'))
        stopped = sync.resume(self.home, self.api)
        self.assertEqual(stopped['status'], 'stale')
        self.assertIn('the plan (revision', stopped['message'])
        self.assertIn('sync --abandon', stopped['message'])
        self.assertEqual((len(json.loads(self.board.read_text())['calls']), json.loads(other.read_text())['calls']), (calls, []))
        self.assertTrue(sync.load_state(self.home)['journal'])  # Kept for the human to set aside deliberately.
        sync.abandon(self.home)
        _, result = self.sync()
        self.assertEqual((result['status'], result['converged']), ('complete', True))

    def test_a_read_only_verify_records_a_board_that_already_matches_and_nothing_else(self):
        self.sync()
        state = sync.load_state(self.home)
        del state['items']['S006-X']  # As after a readback that missed a fresh issue.
        state['last_success'] = None
        self.home.write_json('sync-state.json', state)
        calls = len(json.loads(self.board.read_text())['calls'])
        with mock.patch.dict(os.environ, {'ASFG2_PLANNER_NOW': '2026-12-04T10:00:00+00:00'}):
            result = sync.verify_only(self.home, self.api)
        self.assertEqual((result['status'], result['last_successful_sync']), ('verified', '2026-12-04T10:00:00+00:00'))
        self.assertEqual(sync.load_state(self.home)['items']['S006-X']['issue'], self.number('S006-X'))
        self.assertEqual(len(json.loads(self.board.read_text())['calls']), calls)  # Read-only.
        self.edit_plan(lambda items: items['S006-X'].update(priority='Top'))
        pending = sync.verify_only(self.home, self.api)
        self.assertEqual((pending['status'], pending['pending_operations'], pending['last_successful_sync']),
                         ('not converged', 1, '2026-12-04T10:00:00+00:00'))

    def test_apply_needs_a_named_human_approval(self):
        preview = sync.run_preview(self.home, self.api)
        for approver in (None, 'ASFG2-07'):
            with self.assertRaisesRegex(PlannerError, 'explicit approval'):
                sync.apply(self.home, self.api, preview['token'], approved_by=approver)
        self.assertEqual(json.loads(self.board.read_text())['calls'], [])

    def test_unavailable_github_reports_the_last_successful_sync_and_stale_plans_are_refused(self):
        self.sync()
        self.api.configure(available=False)
        result = sync.run_preview(self.home, self.api)
        self.assertEqual((result['status'], result['last_successful_sync']), ('unavailable', '2026-12-02T12:00:00+00:00'))
        self.assertEqual(sync.apply(self.home, self.api, 'any', approved_by='Pablo')['status'], 'unavailable')
        self.api.configure(available=True)
        token = sync.run_preview(self.home, self.api)['token']
        self.api.external_edit(self.number('S006-X'), 'Priority', 'Top')
        with self.assertRaises(PlannerError):
            sync.apply(self.home, self.api, token, approved_by='Pablo')


if __name__ == '__main__':
    unittest.main()
