"""Explain where the plan stands and what deserves attention, with who can act on each recommendation."""
from __future__ import annotations

from lifecycle import (NEXT, OPEN_STATES, blocker_text, check, completion_findings, current_sprint, open_dependencies,
                       readiness, scope_revision, sprint_items)

PHASES = {
    'draft': 'Sprint Planning: the goal and selected work are being prepared. Nothing may be built yet.',
    'ready': 'Ready: the plan passed its readiness checks and waits for the sprint owner to approve this exact plan and authorize start.',
    'active': 'Active: the team builds the selected items. A write is allowed only for an authorized item, within its paths.',
    'in_review': 'In review: the review page is the evidence record and each criterion is pass, fail or unverified. Code changes need the sprint resumed first.',
    'ready_to_close': 'Ready to close: every criterion has current pass evidence. The sprint owner decides whether to close it as completed.',
    'closed_completed': 'Closed as completed. The receipt links the evidence.',
    'closed_unfinished': 'Closed as unfinished. Open items were carried forward with their owners.',
    'closed_cancelled': 'Closed as cancelled. The receipt records the decision and its rationale.',
}
HUMAN_STEP = ('AUTHORIZATION_MISSING', 'STATEMENT_MISSING', 'PREFLIGHT_NOT_RUN')
HUMAN_EVENTS = ('start', 'close:completed')  # The sprint owner decides these; the Planner records the others.
PLANNER_STEPS = {'ready': 'Record sprint {sprint} as Ready; its readiness checks pass.',
                 'review': 'Save the review page and the criterion assessment (transition review for sprint {sprint}).',
                 'ready-to-close': 'Record sprint {sprint} as Ready to close; every criterion has current pass evidence.'}


def _recommendation(f, issues, effect=None):
    ref = f.get('item')
    return {'issue': issues.get(ref, ref), 'evidence': f['message'], 'action': f['action'], 'owner': f['owner'],
            'effect': effect or (f"prevents {f['blocks']}" if f['blocks'] else 'team judgment'), 'code': f['code']}


def status(plan, sprint_id=None, runtime=None, issues=None, coverage=None):
    """The Planner's advice as data; render() turns it into text."""
    issues = issues or {}
    sprint = current_sprint(plan, sprint_id)
    if sprint is None:
        return backlog_status(plan, issues, coverage)
    owner, state = plan['project'].get('sprint_owner'), sprint['state']
    report = {'project': plan['project'].get('name'), 'product_goal': plan['project'].get('product_goal'),
              'sprint': sprint['id'], 'goal': sprint.get('goal'), 'phase': state, 'phase_explained': PHASES[state],
              'branch': sprint.get('branch'), 'scope_revision': scope_revision(plan, sprint),
              'review_page': next((a.get('link') for a in sprint.get('artifacts', []) if a['id'] == 'review-page'), None),
              'deployments': sprint.get('deployments', []), 'work': [], 'blockers': [], 'judgment': [],
              'missing_evidence': [], 'recommendations': [], 'human_decisions': [], 'next_action': None}
    for item in sprint_items(plan, sprint):
        report['work'].append({'id': item['id'], 'title': item.get('title'), 'status': item.get('status'), 'owner': item.get('owner'),
                               'issue': issues.get(item['id']), 'criteria': {c['id']: c.get('status') for c in item.get('criteria', [])},
                               'blocked_by': [blocker_text(plan, d) for d in open_dependencies(plan, item)]})
        report['missing_evidence'] += [f"{item['id']} {c['id']}" for c in item.get('criteria', [])
                                       if c.get('status') != 'pass' or not c.get('evidence')]
    if state not in OPEN_STATES:
        report['next_action'] = {'action': 'Plan the next sprint from the Product Backlog.', 'owner': owner}
        return report
    event = NEXT[state]
    request = {'revision': sprint.get('reviewed_revision') or 'HEAD'}
    decision = check(plan, sprint['id'], event, request, {'preflight': {'branch': sprint.get('branch'), 'dirty': []},
                                                        'runtime': runtime or {}})
    report['next_transition'] = event
    report['blockers'] = [f for f in decision['findings'] if f['blocks'] and f['code'] not in HUMAN_STEP]
    judgment = [f for f in readiness(plan, sprint, None) if not f['blocks']]
    if state not in ('draft', 'ready'):  # Once work runs, a "done" item that fails the DoD calls for attention too.
        judgment += [f for f in completion_findings(plan, sprint, None) if f['code'] == 'DOD_FAIL' and 'marked done' in f['message']
                     and not any(b['message'] == f['message'] for b in report['blockers'])]
    report['judgment'] = judgment
    report['recommendations'] = [_recommendation(f, issues) for f in report['blockers'] + judgment]
    if report['blockers']:
        first = report['blockers'][0]
        report['next_action'] = {'action': first['action'], 'owner': first['owner'], 'issue': issues.get(first['item'], first['item'])}
    elif event in HUMAN_EVENTS:
        report['next_action'] = {'action': f'Decide whether to {event.replace(":", " as ")} sprint {sprint["id"]}.', 'owner': owner}
    else:
        report['next_action'] = {'action': PLANNER_STEPS[event].format(sprint=sprint['id']), 'owner': 'ASFG2-07'}
    report['human_decisions'] = human_decisions(plan, sprint, event, not report['blockers'])
    return report


def human_decisions(plan, sprint, event, next_clear):
    owner, state, found = plan['project'].get('sprint_owner'), sprint['state'], []
    if state == 'ready':
        found.append(f"{owner}: approve the exact plan (scope revision {scope_revision(plan, sprint)}), then authorize start.")
    if next_clear and event == 'close:completed':
        found.append(f'{owner}: close as completed; every criterion passes.')
    if state in ('active', 'in_review', 'ready_to_close'):
        names = ', '.join(i['id'] for i in sprint_items(plan, sprint) if any(c.get('status') != 'pass' for c in i.get('criteria', [])))
        if names:
            found.append(f'{owner}: or close as unfinished now, carrying {names} forward with their owners.')
    return found


def backlog_status(plan, issues, coverage):
    owner = plan['project'].get('sprint_owner')
    order = plan.get('backlog_order') or {}
    items = sorted(plan['items'], key=lambda i: (i.get('order') or 10**6, i['id']))
    report = {'project': plan['project'].get('name'), 'product_goal': plan['project'].get('product_goal'), 'sprint': None,
              'phase': 'backlog', 'phase_explained': 'No sprint is open. The Product Backlog is being refined; nothing is authorized for implementation.',
              'backlog': [{'id': i['id'], 'title': i.get('title'), 'status': i.get('status'), 'priority': i.get('priority'),
                           'order': i.get('order'), 'source': i.get('source'), 'issue': issues.get(i['id'])} for i in items],
              'coverage': coverage, 'recommendations': [], 'human_decisions': [], 'blockers': [], 'judgment': []}
    for path in (coverage or {}).get('uncovered', []):
        report['recommendations'].append({'issue': path, 'evidence': f'{path} is in the planning folder but not in the backlog.',
                                          'action': 'Add it to the backlog or list it as a reference.', 'owner': 'ASFG2-07', 'effect': 'coverage gap'})
    if not report['product_goal']:
        report['recommendations'].append({'issue': 'Product Goal', 'evidence': 'No Product Goal is recorded for this backlog.',
                                          'action': 'State the Product Goal the backlog serves.', 'owner': owner, 'effect': 'human decision'})
    signals = [f"{i['id']} ({i['priority']})" for i in items if i.get('priority') and i['priority'] != 'Unassigned']
    if not order.get('decided_by'):
        report['recommendations'].append({'issue': 'backlog order', 'evidence': 'Recorded priority signals: ' + '; '.join(signals) + '. The order shown is a proposal.',
                                          'action': 'Decide the backlog order and the next sprint goal.', 'owner': owner, 'effect': 'human decision'})
    selectable = [i['id'] for i in items if i.get('status') in ('approved', 'proposed') and not i.get('sprint')]
    report['human_decisions'].append(f"{owner}: choose the next Sprint Goal and its stories from {', '.join(selectable[:4])}.")
    report['next_action'] = {'action': 'Decide the backlog order and select the next sprint\'s stories; the Planner then drafts the sprint for readiness checks.', 'owner': owner}
    return report


def render(report):
    lines = [f"ASFG2-07 Planner · {report['project']}"]
    if report.get('sprint') is None:
        lines += [f"Phase: {report['phase_explained']}", f"Product Goal: {report.get('product_goal')}", '', 'Product Backlog (proposed order):']
        lines += [f"  {b['order'] or '-'}. {b['id']} [{b['status']}] priority: {b['priority']} — {b['issue'] or b['source']}" for b in report['backlog']]
        if report.get('coverage'):
            lines.append(f"Checked {', '.join(report['coverage']['checked'])}: {report['coverage']['files']} files, {len(report['coverage']['uncovered'])} not in the backlog.")
    else:
        lines += [f"Sprint {report['sprint']} · Goal: {report['goal']}", f"Phase: {report['phase']} — {report['phase_explained']}"]
        if report.get('review_page'):
            lines.append(f"Review page: {report['review_page']}")
        lines += [f"  deployed {d['version']}: {d.get('status')} — {d.get('contents', '')}" for d in report['deployments']]
        lines.append('Selected work:')
        for w in report['work']:
            criteria = ', '.join(f'{k} {v}' for k, v in w['criteria'].items())
            blocked = f" BLOCKED by {'; '.join(w['blocked_by'])}" if w['blocked_by'] else ''
            lines.append(f"  {w['id']} [{w['status']}] owner {w['owner']}: {criteria}{blocked}")
        if report['missing_evidence']:
            lines.append('Missing pass evidence: ' + ', '.join(report['missing_evidence']))
        if report.get('next_transition'):
            lines.append(f"Next transition: {report['next_transition']} — " + ('blocked' if report['blockers'] else 'clear except the human decision'))
    if report['recommendations']:
        lines.append('Recommendations:')
        for r in report['recommendations']:
            lines.append(f"  [{r['effect']}] {r['issue']}: {r['evidence']} → {r['action']} (owner: {r['owner']})")
    lines += [f"Human decisions available: {d}" for d in report.get('human_decisions', [])]
    if report.get('next_action'):
        lines.append(f"NEXT ACTION: {report['next_action']['action']} — owner: {report['next_action']['owner']}")
    return '\n'.join(lines)


def render_decision(decision):
    verdict = {'refused': 'REFUSED', 'done': 'DONE', 'closed': 'CLOSED', 'already_closed': 'ALREADY CLOSED', 'approved': 'APPROVED',
               'recorded': 'RECORDED'}.get(decision.get('status'), str(decision.get('status')).upper())
    lines = [f"{verdict}: {decision.get('event')} for sprint {decision.get('sprint', '')}".rstrip()]
    if decision.get('status') == 'refused':
        lines.append(f"State unchanged: {decision.get('from') or 'see findings'}.")
    for f in decision.get('findings', []):
        lines.append(f"  - [{'blocks ' + f['blocks'] if f['blocks'] else 'team judgment'}] {f['code']}: {f['message']} Remedy: {f['action']} (owner: {f['owner']})")
    for key in ('state', 'receipt', 'scope_revision'):
        if decision.get(key) and decision.get('status') != 'refused':
            lines.append(f'  {key}: {decision[key]}')
    for entry in decision.get('carried_forward') or []:
        lines.append(f"  carried forward: {entry['item']} → {entry['owner']} (open: {', '.join(entry['open_criteria']) or 'DoD'})")
    if decision.get('retried'):
        lines.append('  retried: the runtime state was read back first; the same receipt was completed, not duplicated.')
    return '\n'.join(lines)
