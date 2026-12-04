"""Carry out Planner decisions. Every change passes lifecycle.check first; a refusal writes nothing."""
from __future__ import annotations

import os

import review_page
from lifecycle import (CLOSED, CRITERION_STATUSES, PLANNER_OWNERS, authorization, check, finding, index,
                       scope_revision, sprint_items, sprint_of, unfinished)
from store import INACTIVE, PlannerError, now

FAULT = 'ASFG2_PLANNER_FAULT'  # A simulated crash point, used only by tests and demonstrations.


class Interrupted(PlannerError):
    """The command stopped part-way; running it again reads back state before doing anything else."""


def _fault(point, fault):
    if (fault or os.environ.get(FAULT)) == point:
        raise Interrupted(f'Interrupted at {point} (simulated). Run the same command again; it reads back state first.')


def _refused(event, findings):
    return {'status': 'refused', 'event': event, 'allowed': False, 'findings': findings}


def _log(sprint, event, source, target, request, **evidence):
    sprint.setdefault('transitions', []).append({
        'event': event, 'from': source, 'to': target, 'actor': request.get('actor') or 'ASFG2-07', 'at': now(),
        'reason': request.get('reason') or request.get('statement') or '', 'evidence': evidence})


def _refresh_review(home, plan, sprint, issues=None):
    if sprint['state'] in ('draft', 'ready'):
        return None
    name = f"review/sprint-{sprint['id']}.md"
    home.write_text(name, review_page.render(plan, sprint, issues))
    for artifact in sprint.get('artifacts', []):
        if artifact['id'] == 'review-page':
            artifact['link'] = name
    return name


def approve(home, sprint_id, actor, statement=''):
    """Record a human approval of the exact current plan; a later scope change makes it stale."""
    with home.lock():
        plan = home.load_plan()
        revision, sprint = plan.get('revision', 0), sprint_of(plan, sprint_id)
        if sprint is None:
            raise PlannerError(f'Sprint {sprint_id} is not in the plan.')
        found = authorization(plan, {'actor': actor}, 'approve')
        if sprint['state'] != 'ready':
            found.append(finding('WRONG_STATE', f"Sprint {sprint_id} is {sprint['state']}; approval needs a Ready plan.",
                                 'Make the plan Ready first.', 'ASFG2-07', 'approve'))
        if found:
            return _refused('approve', found)
        scope = scope_revision(plan, sprint)
        sprint.setdefault('approvals', []).append({'kind': 'plan', 'actor': actor, 'scope_revision': scope,
                                                   'at': now(), 'statement': statement})
        home.save_plan(plan, revision)
        return {'status': 'approved', 'sprint': sprint_id, 'scope_revision': scope, 'actor': actor}


def record_evidence(home, item_id, criterion_id, status, owner, link=None, **details):
    """A specialist records evidence it owns. Losing verification reopens a Ready-to-close sprint."""
    with home.lock():
        plan = home.load_plan()
        revision, item = plan.get('revision', 0), index(plan).get(item_id)
        criterion = next((c for c in (item or {}).get('criteria', []) if c['id'] == criterion_id), None)
        if criterion is None:
            raise PlannerError(f'{item_id} has no criterion {criterion_id}.')
        if not owner or owner in PLANNER_OWNERS:
            return _refused('evidence', [finding('EVIDENCE_OWNER', 'The Planner checks evidence; the specialist who produced it records it.',
                                                 f"Have {criterion.get('owner') or item.get('owner')} record it.", criterion.get('owner'), 'evidence', item_id, criterion_id)])
        if status not in CRITERION_STATUSES or (status == 'pass' and not link):
            raise PlannerError('Status must be pass, fail or unverified, and pass needs a link.')
        criterion['status'] = status
        if link:
            criterion.setdefault('evidence', []).append(dict({'link': link, 'owner': owner, 'recorded_at': now()}, **details))
        sprint = sprint_of(plan, item.get('sprint') or '')
        reopened = bool(sprint and sprint['state'] == 'ready_to_close' and status != 'pass')
        if reopened:
            sprint['state'] = 'in_review'
            _log(sprint, 'reopen', 'ready_to_close', 'in_review', {'actor': owner, 'reason': f'{criterion_id} lost verification'})
        if sprint:
            _refresh_review(home, plan, sprint)
        home.save_plan(plan, revision)
        return {'status': 'recorded', 'item': item_id, 'criterion': criterion_id, 'reopened': reopened}


def transition(home, sprint_id, event, request=None, preflight=None, fault=None):
    """Request one lifecycle transition. Returns the decision, and on success what was written."""
    request = dict(request or {})
    outcome = request.get('outcome')
    if event == 'close' and outcome not in CLOSED:
        raise PlannerError('close needs an outcome: completed, unfinished or cancelled.')
    key = 'close:' + outcome if event == 'close' else event
    with home.lock():
        plan, runtime = home.load_plan(), home.load_runtime()
        revision, sprint = plan.get('revision', 0), sprint_of(plan, sprint_id)
        if sprint is not None and event == 'close':
            if sprint['state'] == CLOSED[outcome]:  # A repeated close: report the one receipt, write nothing.
                return {'status': 'already_closed', 'event': key, 'allowed': True, 'findings': [],
                        'receipt': sprint['closure']['receipt'], 'state': sprint['state']}
            if sprint.get('closing'):
                if sprint['closing']['outcome'] != outcome:
                    return _refused(key, [finding('CLOSE_IN_PROGRESS', f"An {sprint['closing']['outcome']} closure is already under way.",
                                                  f"Repeat the {sprint['closing']['outcome']} close to finish it.", plan['project'].get('sprint_owner'), key)])
                return _finish_close(home, plan, revision, sprint, retried=True)
        decision = check(plan, sprint_id, key, request, {'preflight': preflight, 'runtime': runtime})
        if not decision['allowed']:
            return dict(decision, status='refused')
        source, target = sprint['state'], decision['to']
        if event == 'close':
            return _begin_close(home, plan, revision, sprint, outcome, request, fault)
        written = []
        if event == 'start':
            items = {i['id']: i.get('paths', []) for i in sprint_items(plan, sprint)}
            readback = home.save_runtime({'active': True, 'sprint_id': sprint_id, 'items': items, 'since': now()})
            if readback.get('sprint_id') != sprint_id or not readback.get('active'):
                raise PlannerError('The runtime start could not be verified; the plan was left Ready. Read the runtime state before retrying.')
            for item in sprint_items(plan, sprint):
                item['sprint'] = sprint_id
                if item.get('status') in ('proposed', 'approved'):
                    item['status'] = 'in_progress'
            written.append('runtime.json')
        if event == 'review':
            sprint['reviewed_revision'] = request['revision']
            sprint['assessment'] = {c['id']: c.get('status') for i in sprint_items(plan, sprint) for c in i.get('criteria', [])}
        if event == 'ready':
            sprint['ready_revision'] = decision['scope_revision']
        sprint['state'] = target
        page = _refresh_review(home, plan, sprint)
        written += [page] if page else []
        _log(sprint, key, source, target, request, scope_revision=decision['scope_revision'],
             preflight=preflight if event == 'start' else None, review_page=page)
        home.save_plan(plan, revision)
        return dict(decision, status='done', state=target, written=written + ['plan.json'])


def _begin_close(home, plan, revision, sprint, outcome, request, fault):
    carry = request.get('carry_forward') or {}
    open_items = [] if outcome == 'completed' else unfinished(plan, sprint)
    receipt_name = f"receipts/sprint-{sprint['id']}-closeout.json"
    receipt = {'receipt': receipt_name, 'sprint': sprint['id'], 'goal': sprint.get('goal'), 'outcome': outcome,
               'from_state': sprint['state'], 'authorized_by': request['actor'], 'statement': request['statement'],
               'at': now(), 'scope_revision': scope_revision(plan, sprint), 'reviewed_revision': sprint.get('reviewed_revision'),
               'criteria': [{'item': i['id'], 'criterion': c['id'], 'status': c.get('status'),
                             'evidence': [e.get('link') for e in c.get('evidence', [])]}
                            for i in sprint_items(plan, sprint) for c in i.get('criteria', [])],
               'outstanding_artifacts': [a['id'] for a in sprint.get('artifacts', []) if a.get('required') and not a.get('link')],
               'carry_forward': [{'item': i['id'], 'owner': carry.get(i['id']) or i.get('owner'),
                                  'open_criteria': [c['id'] for c in i.get('criteria', []) if c.get('status') != 'pass']}
                                 for i in open_items],
               'stop': None}
    home.write_json(receipt_name, receipt)  # The receipt is saved before the runtime stop, as the state machine requires.
    sprint['closing'] = {'outcome': outcome, 'receipt': receipt_name, 'from_state': sprint['state'],
                         'authorized_by': request['actor'], 'statement': request['statement'], 'at': receipt['at'],
                         'carry_forward': receipt['carry_forward']}
    revision = home.save_plan(plan, revision)
    _fault('after-receipt', fault)
    return _finish_close(home, plan, revision, sprint, retried=False)


def _finish_close(home, plan, revision, sprint, retried):
    runtime = home.load_runtime()  # Read back before acting: a retry may find the stop already done.
    readback = home.save_runtime(dict(INACTIVE)) if runtime.get('sprint_id') == sprint['id'] and runtime.get('active') else runtime
    if readback.get('active') and readback.get('sprint_id') == sprint['id']:
        raise PlannerError('The runtime stop could not be verified; the sprint stays in closing. Repeat the close.')
    closing = sprint.pop('closing')
    target = CLOSED[closing['outcome']]
    items = index(plan)
    for entry in closing['carry_forward']:
        item = items[entry['item']]
        item.update({'sprint': None, 'carried_from': sprint['id'], 'carry_forward_owner': entry['owner'], 'status': 'approved'})
    receipt = home.read_json(closing['receipt'])
    receipt['stop'] = {'verified_at': now(), 'runtime_readback': readback, 'retried': retried}
    home.write_json(closing['receipt'], receipt)
    sprint['state'] = target
    sprint['closure'] = {k: closing[k] for k in ('outcome', 'receipt', 'authorized_by', 'statement', 'at')}
    _log(sprint, 'close:' + closing['outcome'], closing['from_state'], target,
         {'actor': closing['authorized_by'], 'statement': closing['statement']}, receipt=closing['receipt'], retried=retried)
    _refresh_review(home, plan, sprint)
    home.save_plan(plan, revision)
    return {'status': 'closed', 'event': 'close:' + closing['outcome'], 'allowed': True, 'findings': [], 'state': target,
            'receipt': closing['receipt'], 'carried_forward': closing['carry_forward'], 'retried': retried,
            'runtime': readback}
