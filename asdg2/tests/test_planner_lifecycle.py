"""Tests for the ASFG2-07 lifecycle gates and the engine that applies them, on a copy of the Sprint 006 fixture."""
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
import advice  # noqa: E402
import engine  # noqa: E402
import lifecycle  # noqa: E402
from store import Home  # noqa: E402

FIXTURE = ROOT / 'asdg2/tests/fixtures/sprint-006'
CLEAN = {'branch': 'sprint-007', 'dirty': []}


def codes(result):
    return [f['code'] for f in result['findings']]


class PlannerCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asfg2-planner-')
        self.addCleanup(temporary.cleanup)
        shutil.copytree(FIXTURE, Path(temporary.name) / 'home')
        self.home = Home(Path(temporary.name) / 'home')
        patcher = mock.patch.dict(os.environ, {'ASFG2_PLANNER_NOW': '2026-12-02T12:00:00+00:00'})
        patcher.start()
        self.addCleanup(patcher.stop)

    def edit(self, change):
        plan = self.home.load_plan()
        change(plan)
        self.home.write_json('plan.json', plan)

    def files(self):
        return {p.relative_to(self.home.root).as_posix(): p.read_bytes() for p in self.home.root.rglob('*') if p.is_file() and p.name != '.lock'}

    def item(self, plan, name):
        return next(i for i in plan['items'] if i['id'] == name)

    def prepare_sprint_007(self, plan):
        """Close 006 by hand and give 007 a complete draft, so only the start gate is under test."""
        plan['sprints'][0]['state'] = 'closed_unfinished'
        plan['sprints'][1].update(goal='LifeBucket changes reach the designated Google Sheet.', items=['S007-SHEETS'],
                                  artifacts=[{'id': 'review-page', 'title': 'Sprint review page', 'owner': 'ASFG2-07', 'gate': 'review', 'required': True}])
        self.item(plan, 'S007-SHEETS').update(owner='09 Build and Test', paths=['app/sync/'], goal_link='Is the goal.',
                                              criteria=[{'id': 'AC1', 'text': 'A change reaches the Sheet', 'status': 'unverified', 'hosted': True}])


class GateTests(PlannerCase):
    def test_a_premature_start_is_refused_and_changes_nothing(self):
        before = self.files()
        result = engine.transition(self.home, '007', 'start', {'actor': 'Pablo'}, CLEAN)
        self.assertEqual(result['status'], 'refused')
        for code in ('WRONG_STATE', 'GOAL_MISSING', 'NO_ITEMS', 'APPROVAL_MISSING', 'RUNTIME_BUSY'):
            self.assertIn(code, codes(result))
        self.assertEqual(self.files(), before)

    def test_start_needs_a_current_human_approval_and_the_branch_preflight(self):
        self.edit(self.prepare_sprint_007)
        self.home.save_runtime({'active': False, 'sprint_id': None, 'items': {}, 'since': None})
        self.assertEqual(engine.transition(self.home, '007', 'ready')['status'], 'done')
        self.assertIn('APPROVAL_MISSING', codes(engine.transition(self.home, '007', 'start', {'actor': 'Pablo'}, CLEAN)))
        self.assertIn('AUTHORIZATION_NOT_HUMAN', codes(engine.approve(self.home, '007', 'ASFG2-07')))
        self.assertEqual(engine.approve(self.home, '007', 'Pablo', 'Approved as written.')['status'], 'approved')
        self.edit(lambda plan: self.item(plan, 'S007-SHEETS')['criteria'].append({'id': 'AC2', 'text': 'Errors are visible', 'status': 'unverified'}))
        self.assertIn('APPROVAL_STALE', codes(engine.transition(self.home, '007', 'start', {'actor': 'Pablo'}, CLEAN)))
        engine.approve(self.home, '007', 'Pablo')
        before = self.files()
        for facts, code in (({'branch': 'sprint-007', 'dirty': ['app/x.ts']}, 'PREFLIGHT_DIRTY'),
                            ({'branch': 'main', 'dirty': []}, 'PREFLIGHT_BRANCH'), (None, 'PREFLIGHT_NOT_RUN')):
            self.assertEqual(codes(engine.transition(self.home, '007', 'start', {'actor': 'Pablo'}, facts)), [code])
        self.assertIn('AUTHORIZATION_MISSING', codes(engine.transition(self.home, '007', 'start', {}, CLEAN)))
        self.assertEqual(self.files(), before)  # Every refusal kept the prior state.
        self.assertEqual(engine.transition(self.home, '007', 'start', {'actor': 'Pablo'}, CLEAN)['state'], 'active')
        self.assertEqual(self.home.load_runtime()['items'], {'S007-SHEETS': ['app/sync/']})

    def test_a_write_needs_an_active_sprint_and_an_authorized_unblocked_item(self):
        check = lambda path, item: lifecycle.check_write(self.home.load_plan(), self.home.load_runtime(), path, item)  # noqa: E731
        missing = check('app/screens/home.tsx', None)
        self.assertEqual(codes(missing), ['WORK_ITEM_MISSING'])
        self.assertIn('S006-FIX', missing['findings'][0]['message'])
        self.assertTrue(check('app/screens/home.tsx', 'S006-FIX')['allowed'])
        self.assertEqual(codes(check('app/storage/db.ts', 'S006-FIX')), ['PATH_OUT_OF_SCOPE'])
        self.assertEqual(codes(check('app/storage/db.ts', 'S006-RELOAD')), ['DEPENDENCY_OPEN'])
        self.assertEqual(codes(check('app/sync/a.ts', 'S007-SHEETS')), ['WORK_ITEM_NOT_IN_SPRINT'])
        self.assertEqual(codes(check('app/release/a.ts', 'S006-REL1')), ['WORK_ITEM_DONE'])
        engine.transition(self.home, '006', 'review', {'revision': 'r2def45'})
        self.assertEqual(codes(check('app/screens/home.tsx', 'S006-FIX')), ['SPRINT_NOT_ACTIVE'])
        self.assertEqual(codes(engine.transition(self.home, '006', 'resume', {'actor': 'Pablo'})), ['REASON_MISSING'])
        engine.transition(self.home, '006', 'resume', {'actor': 'Pablo', 'reason': 'AC16 needs a code fix.'})
        self.assertTrue(check('app/screens/home.tsx', 'S006-FIX')['allowed'])
        self.home.save_runtime({'active': False, 'sprint_id': None, 'items': {}, 'since': None})
        self.assertEqual(codes(check('app/screens/home.tsx', 'S006-FIX')), ['NO_ACTIVE_SPRINT'])


class CloseTests(PlannerCase):
    def test_completed_close_is_refused_while_hosted_checks_are_pending(self):
        self.assertEqual(engine.transition(self.home, '006', 'review', {'revision': 'r2def45'})['state'], 'in_review')
        before = self.files()
        result = engine.transition(self.home, '006', 'close', {'outcome': 'completed', 'actor': 'Pablo', 'statement': 'Close it.'})
        self.assertEqual(result['status'], 'refused')
        pending = {f['criterion'] for f in result['findings'] if f['code'] == 'HOSTED_CHECK_PENDING'}
        self.assertEqual(pending, {'AC15', 'AC16', 'AC17', 'AC18', 'AC19'})
        self.assertIn('marked done but fails', ' '.join(f['message'] for f in result['findings'] if f['code'] == 'DOD_FAIL'))
        self.assertEqual(self.files(), before)
        self.assertEqual(engine.transition(self.home, '006', 'ready-to-close')['status'], 'refused')
        self.assertEqual(self.home.load_plan()['sprints'][0]['state'], 'in_review')

    def test_unfinished_close_needs_the_human_and_carries_work_forward(self):
        request = {'outcome': 'unfinished', 'statement': 'Close 006 unfinished; carry the rest forward.', 'carry_forward': {'S006-X': 'Pablo'}}
        self.assertEqual(codes(engine.transition(self.home, '006', 'close', dict(request, actor='ASFG2-07'))), ['AUTHORIZATION_NOT_HUMAN'])
        self.assertEqual(codes(engine.transition(self.home, '006', 'close', dict(request, actor='Pablo', statement=''))), ['STATEMENT_MISSING'])
        result = engine.transition(self.home, '006', 'close', dict(request, actor='Pablo'))
        self.assertEqual((result['status'], result['state']), ('closed', 'closed_unfinished'))
        receipt = self.home.read_json(result['receipt'])
        carried = {entry['item']: entry for entry in receipt['carry_forward']}
        self.assertEqual(carried['S006-FIX']['open_criteria'], ['AC16', 'AC17', 'AC18'])
        self.assertEqual((carried['S006-X']['owner'], carried['S006-REL1']['owner']), ('Pablo', '11 DevOps'))
        self.assertFalse(receipt['stop']['runtime_readback']['active'])
        self.assertFalse(self.home.load_runtime()['active'])
        plan = self.home.load_plan()
        self.assertEqual({(i['sprint'], i['carried_from'], i['status']) for i in plan['items'] if i['id'] in carried}, {(None, '006', 'approved')})
        self.assertEqual(plan['sprints'][0]['transitions'][-1]['actor'], 'Pablo')

    def test_an_interrupted_close_is_retried_safely_and_yields_one_receipt(self):
        request = {'outcome': 'unfinished', 'actor': 'Pablo', 'statement': 'Close 006 unfinished.'}
        with self.assertRaises(engine.Interrupted):
            engine.transition(self.home, '006', 'close', request, fault='after-receipt')
        self.assertTrue(self.home.load_runtime()['active'])
        self.assertIsNone(self.home.read_json('receipts/sprint-006-closeout.json')['stop'])
        self.assertEqual(codes(engine.transition(self.home, '006', 'close', dict(request, outcome='cancelled'))), ['CLOSE_IN_PROGRESS'])
        retried = engine.transition(self.home, '006', 'close', request)
        self.assertTrue(retried['retried'])
        again = engine.transition(self.home, '006', 'close', request)
        self.assertEqual((again['status'], again['receipt']), ('already_closed', retried['receipt']))
        self.assertEqual(len(list((self.home.root / 'receipts').iterdir())), 1)
        self.assertTrue(self.home.read_json(retried['receipt'])['stop']['retried'])
        self.assertIn('WRONG_STATE', codes(engine.transition(self.home, '006', 'close', dict(request, outcome='completed'))))

    def test_full_specialist_evidence_reaches_ready_to_close_and_completed_closure(self):
        def complete(plan):
            sprint = plan['sprints'][0]
            for deployment in sprint['deployments']:
                deployment['status'] = 'live'
            for item in lifecycle.sprint_items(plan, sprint):
                item['status'] = 'done'
                item['dod'] = {k: [{'link': f'https://example.invalid/{k}', 'owner': '09 Build and Test'}] for k in ('tests', 'docs')}
                for c in item['criteria']:
                    c.update(status='pass', accepted_by='Pablo', evidence=[{'link': 'https://example.invalid/' + c['id'], 'owner': '10 Review and Release',
                                                                            'deployed_version': c.get('awaits') or 'release-1'}])
        self.edit(complete)
        engine.transition(self.home, '006', 'review', {'revision': 'r3'})
        self.assertEqual(engine.transition(self.home, '006', 'ready-to-close')['state'], 'ready_to_close')
        self.assertEqual(engine.record_evidence(self.home, 'S006-X', 'X1', 'pass', 'ASFG2-07', 'https://x')['status'], 'refused')
        reopened = engine.record_evidence(self.home, 'S006-X', 'X1', 'unverified', '09 Build and Test', 'https://example.invalid/x1-rerun')
        self.assertTrue(reopened['reopened'])
        engine.record_evidence(self.home, 'S006-X', 'X1', 'pass', '09 Build and Test', 'https://example.invalid/x1-pass')
        engine.transition(self.home, '006', 'ready-to-close')
        closed = engine.transition(self.home, '006', 'close', {'outcome': 'completed', 'actor': 'Pablo', 'statement': 'Everything passes.'})
        self.assertEqual((closed['state'], closed['carried_forward']), ('closed_completed', []))
        self.assertIn('Closed **completed** by Pablo', (self.home.root / 'review/sprint-006.md').read_text())


class AdviceTests(PlannerCase):
    def test_advice_names_goal_phase_next_action_and_separates_judgment(self):
        report = advice.status(self.home.load_plan(), runtime=self.home.load_runtime())
        self.assertEqual((report['phase'], report['next_action']['owner']), ('active', 'ASFG2-07'))
        engine.transition(self.home, '006', 'review', {'revision': 'r2def45'})
        report = advice.status(self.home.load_plan(), runtime=self.home.load_runtime())
        self.assertEqual((report['sprint'], report['phase'], report['next_transition']), ('006', 'in_review', 'ready-to-close'))
        self.assertIn('AC14-AC19', report['goal'])
        self.assertEqual(report['next_action']['owner'], '10 Review and Release')
        self.assertIn('AC15', report['next_action']['action'])
        deploy = [r for r in report['recommendations'] if r['code'] == 'HOSTED_CHECK_PENDING' and 'release-2' in r['action']]
        self.assertEqual({r['owner'] for r in deploy}, {'Pablo'})
        judged = {(r['code'], r['issue']) for r in report['recommendations'] if r['effect'] == 'team judgment'}
        self.assertEqual(judged, {('DEPENDENCY_OPEN', 'S006-RELOAD'), ('GOAL_UNLINKED', 'S006-X')})
        self.assertTrue(all(r['issue'] and r['evidence'] and r['action'] and r['owner'] for r in report['recommendations']))
        self.assertIn('prevents ready-to-close', {r['effect'] for r in report['recommendations'] if r['code'] == 'DOD_FAIL'})
        page = (self.home.root / 'review/sprint-006.md').read_text()
        self.assertIn('Deploy release-2', page)
        self.assertIn('What I need from Pablo', page)

    def test_the_workshop_backlog_is_read_with_its_recorded_priorities_and_gaps(self):
        plan = json.loads((ROOT / 'docs/planning/planner/plan.json').read_text())
        report = advice.status(plan)
        self.assertEqual((report['phase'], report['next_action']['owner']), ('backlog', 'Pablo'))
        self.assertTrue(all((ROOT / i['source'].split('#')[0]).is_file() for i in plan['items']), 'every source file exists')
        self.assertIn('Next story', ' '.join(r['evidence'] for r in report['recommendations']))
        self.assertIn('Product Goal', [r['issue'] for r in report['recommendations']])


if __name__ == '__main__':
    unittest.main()
