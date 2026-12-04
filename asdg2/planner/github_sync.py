"""Show the plan as GitHub Issues in a Project, and reconcile board edits without losing either side's decisions.

Identity is a marker in each issue body, never a title. Each field merges three ways against the value last
synchronized: one-sided changes flow, two-sided changes become visible conflicts. Status is the Planner's:
a board move to Done is accepted only through the same evidence gate as every other entry point.
A sync succeeds only when GitHub reads back exactly as planned and a second preview is empty.
"""
from __future__ import annotations

import copy
import hashlib
import json
import re

from lifecycle import blocker_text, current_sprint, item_done_findings, open_dependencies, sprint_of
from store import PlannerError, now

MARKER = '<!-- asfg2-planner:{} -->'
MARKER_PATTERN = re.compile(r'<!-- asfg2-planner:([A-Za-z0-9_.:-]+) -->')
DISPLAY = {'Status': 'Plan Status', 'Priority': 'Plan Priority', 'Order': 'Backlog Order', 'Sprint': 'Plan Sprint',
           'Sprint Goal': 'Sprint Goal', 'Owner': 'Plan Owner', 'Type': 'Item Type', 'Parent': 'Parent Item',
           'Blocked by': 'Blocked By', 'Evidence': 'Acceptance Evidence'}  # Logical key → GitHub Project field name.
FIELDS = tuple(DISPLAY)
ISSUE_KEYS = ('title', 'body', 'state')
KEYS = ISSUE_KEYS + FIELDS
STATUSES = ('Backlog', 'Planned', 'Ready', 'In progress', 'In review', 'Blocked', 'Done')
DECISIONS = {'Priority': 'priority', 'Order': 'order', 'Owner': 'owner'}  # Human decisions made on the board are adopted.
ADOPTABLE = dict(DECISIONS, title='title')
STATE_FILE = 'sync-state.json'
TEXT_LIMIT = 1000
BOARD = {'draft': 'Planned', 'ready': 'Ready', 'active': 'In progress', 'in_review': 'In review', 'ready_to_close': 'In review'}
SUGGESTED_VIEWS = (('Product backlog', 'Table; sort by Backlog Order ascending; hide Plan Status Done.'),
                   ('Current sprint', 'Board grouped by Plan Status; show only Plan Sprint {sprint}.'),
                   ('Blocked or unfinished', 'Table; show Plan Status Blocked, In progress and In review, with Blocked By and Plan Owner.'))


class GitHubUnavailable(Exception):
    """GitHub could not be read; nothing is known to have changed."""


class GitHubWriteFailed(Exception):
    """A write failed or its outcome is unknown; the journal keeps it for a read-back retry."""


def label(key):
    return DISPLAY.get(key, key)


def done(plan, item):
    """Done on GitHub means the evidence gate passes, not merely that someone marked it done."""
    sprint = sprint_of(plan, item.get('sprint') or '') or {}
    return item.get('status') == 'done' and not item_done_findings(plan, sprint, item)


def board_status(plan, item):
    if done(plan, item):
        return 'Done'
    if open_dependencies(plan, item):
        return 'Blocked'
    sprint = sprint_of(plan, item.get('sprint') or '')
    return BOARD.get(sprint['state'], 'Backlog') if sprint else 'Backlog'


def source_link(plan, path):
    """A clickable link to the planning source in the plan's own repository, keeping any anchor."""
    repository, ref = plan['project'].get('repository'), plan['project'].get('source_ref') or 'main'
    if not path or path.startswith('http') or not repository or '/' not in path:
        return path or 'not recorded'
    return f'[{path}](https://github.com/{repository}/blob/{ref}/{path})'


def body(plan, item):
    lines = [MARKER.format(item['id']), f"**{item.get('type', 'story').title()}** {item['id']}"
             + (f" · parent {item['parent']}" if item.get('parent') else '') + f" · owner {item.get('owner') or 'unassigned'}",
             f"Source: {source_link(plan, item.get('source'))}"]
    if item.get('criteria_source'):
        lines.append(f"Acceptance criteria: {source_link(plan, item['criteria_source'])}")
    if item.get('goal_link'):
        lines.append(f"Serves the Sprint Goal: {item['goal_link']}")
    lines += [f"Blocked by {blocker_text(plan, d)}" for d in open_dependencies(plan, item)]
    if item.get('notes'):
        lines.append(f"Note: {item['notes']}")
    if item.get('carried_from'):
        lines.append(f"Carried forward from sprint {item['carried_from']} by decision of the sprint owner; owner {item.get('carry_forward_owner')}.")
    if item.get('criteria'):
        lines += ['', '| Criterion | Status | Evidence (owner) |', '| --- | --- | --- |']
        lines += [f"| {c['id']} | {c.get('status')} | " + ('; '.join(f"{e['link']} ({e.get('owner')})" for e in c.get('evidence', []) if e.get('link')) or '—') + ' |'
                  for c in item['criteria']]
    lines += ['', '_Kept by ASFG2-07 from the plan. Comment here; change scope and status through the Planner._']
    return '\n'.join(lines)


def _text(value):
    return value if len(value) <= TEXT_LIMIT else value[:TEXT_LIMIT - 1] + '…'


def desired(plan):
    """The record each backlog item should have on GitHub."""
    records = {}
    for item in plan['items']:
        sprint = sprint_of(plan, item.get('sprint') or '')
        criteria = item.get('criteria', [])
        passed = [c for c in criteria if c.get('status') == 'pass']
        links = [e['link'] for c in passed for e in c.get('evidence', []) if e.get('link')]
        evidence = (f'{len(passed)}/{len(criteria)} criteria pass' + (' · ' + ' '.join(links) if links else '')) if criteria else ''
        records[item['id']] = {
            'title': item['title'], 'body': body(plan, item), 'state': 'CLOSED' if done(plan, item) else 'OPEN',
            'Status': board_status(plan, item), 'Priority': _text(item.get('priority') or ''), 'Order': str(item.get('order') or ''),
            'Sprint': item.get('sprint') or '', 'Sprint Goal': _text((sprint or {}).get('goal') or ''), 'Owner': item.get('owner') or '',
            'Type': item.get('type', 'story'), 'Parent': item.get('parent') or '',
            'Blocked by': _text('; '.join(blocker_text(plan, d) for d in open_dependencies(plan, item))), 'Evidence': _text(evidence)}
    return records


def remote_records(snapshot):
    """Marked issues by planner id, duplicated ids, and issues the Planner does not manage."""
    found, duplicates, unmanaged = {}, {}, []
    for issue in snapshot['issues']:
        match = MARKER_PATTERN.search(issue.get('body') or '')
        if not match:
            unmanaged.append(issue['number'])
            continue
        record = dict({k: issue.get(k) or '' for k in ISSUE_KEYS}, **{f: issue.get('fields', {}).get(f, '') for f in FIELDS})
        record.update(number=issue['number'], url=issue.get('url'), in_project=issue.get('in_project', False))
        if match.group(1) in found:
            duplicates.setdefault(match.group(1), [found[match.group(1)]['number']]).append(issue['number'])
        found[match.group(1)] = record
    return found, duplicates, unmanaged


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode('utf-8')).hexdigest()[:16]


def preview(plan, state, snapshot, resolutions=None):
    """What a sync would do. Never writes; its token pins plan, base, board, target and resolutions for apply."""
    resolutions = dict(resolutions or {})
    remote, duplicates, unmanaged = remote_records(snapshot)
    want, conflicts, adoptions = desired(plan), [], []
    for name, numbers in duplicates.items():
        conflicts.append({'item': name, 'field': None, 'kind': 'duplicate_issue', 'remote': numbers, 'resolve': [],
                          'message': f'{name} is marked on issues {numbers}; close all but one of them on GitHub, then preview again.'})
    for name, local in want.items():
        record, entry = remote.get(name), state['items'].get(name, {})
        if name in duplicates:
            continue
        if record is None:
            if entry.get('issue'):
                conflicts.append({'item': name, 'field': None, 'kind': 'missing_issue', 'remote': entry['issue'], 'resolve': [],
                                  'message': f"Issue #{entry['issue']} for {name} lost its marker or was deleted; restore it on GitHub. It is not recreated blindly."})
            continue
        base = entry.get('base') or {}
        for key in KEYS:
            mine, theirs, old = local[key], record[key], base.get(key)
            unbased = old is None
            fresh = unbased and ((key in FIELDS and theirs == '') or (key == 'state' and theirs == 'OPEN'))
            if mine == theirs or (not unbased and theirs == old) or fresh:
                continue  # Equal, changed only in the plan, or never set on GitHub: the second pass pushes it.
            choice = resolutions.get(f'{name}:{key}')
            item = next(i for i in plan['items'] if i['id'] == name)
            gate = item_done_findings(plan, sprint_of(plan, item.get('sprint') or '') or {}, item) if key == 'Status' and theirs == 'Done' else None
            adoptable = key in ADOPTABLE or (gate is not None and not gate)
            if choice == 'local':
                continue  # Re-assert the plan's value; the push happens in the second pass.
            if not unbased and mine == old and (key in DECISIONS or (key == 'Status' and gate is not None and not gate)):
                adoptions.append({'item': name, 'field': key, 'value': theirs, 'by': 'GitHub board'})
                continue
            if choice == 'remote' and adoptable:
                adoptions.append({'item': name, 'field': key, 'value': theirs, 'by': 'resolution'})
                continue
            if gate:
                kind, message = 'done_without_evidence', f'The board moved {name} to Done, but ' + ' '.join(f['message'] for f in gate[:3])
            elif unbased:
                kind, message = 'unbased', f'{name} {label(key)} differs from the plan and was never synchronized.'
            elif mine == old:
                kind, message = 'board_edit', f'{name} {label(key)} was edited on GitHub; the Planner owns it.'
            else:
                kind, message = 'concurrent_edit', f'{name} {label(key)} changed in the plan and on GitHub since the last sync.'
            conflicts.append({'item': name, 'field': key, 'kind': kind, 'base': old, 'local': mine, 'remote': theirs, 'message': message,
                              'resolve': ['local', 'remote'] if adoptable else ['local']})
    adopted = adopt(plan, adoptions)
    want = desired(adopted)
    held = {(c['item'], c['field']) for c in conflicts}
    operations = [] if snapshot.get('project') else [{'op': 'create_project'}]
    operations += [{'op': 'create_field', 'field': f} for f in FIELDS if f not in (snapshot.get('project') or {}).get('fields', [])]
    for name, local in want.items():
        record = remote.get(name)
        if name in duplicates or (record is None and state['items'].get(name, {}).get('issue')):
            continue
        if record is None:
            operations.append({'op': 'create_issue', 'item': name, 'title': local['title'], 'body': local['body']})
            record = dict({k: '' for k in KEYS}, state='OPEN', title=local['title'], body=local['body'], in_project=False)
        if not record['in_project']:
            operations.append({'op': 'add_item', 'item': name})
        for key in KEYS:
            if (name, key) not in held and local[key] != record[key]:
                kind = 'update_issue' if key in ISSUE_KEYS else 'set_field'
                operations.append({'op': kind, 'item': name, 'field': key, 'value': local[key], 'before': record[key]})
    pinned = dict(snapshot, project=dict(snapshot['project'], views=None) if snapshot.get('project') else None)  # A new view is not a change.
    token = digest({'plan': plan, 'state': state['items'], 'snapshot': pinned, 'resolutions': resolutions})
    return {'status': 'preview', 'token': token, 'operations': operations, 'conflicts': conflicts, 'adoptions': adoptions,
            'unmanaged': unmanaged, 'orphans': sorted(n for n in set(remote) - set(want) if remote[n]['in_project'] or remote[n]['state'] != 'CLOSED'),
            'retired': len([n for n in set(remote) - set(want) if not remote[n]['in_project'] and remote[n]['state'] == 'CLOSED']),
            'ready_to_apply': not conflicts,
            'converged': not operations and not conflicts and not adoptions,
            'target': {'repository': snapshot.get('repository'), 'project': snapshot.get('project')}}


def adopt(plan, adoptions):
    result = copy.deepcopy(plan)
    items = {i['id']: i for i in result['items']}
    for change in adoptions:
        item = items[change['item']]
        if change['field'] == 'Status':
            item['status'] = 'done'
        elif change['field'] == 'Order':
            item['order'] = int(change['value']) if str(change['value']).isdigit() else change['value']
        else:
            item[ADOPTABLE[change['field']]] = change['value']
    return result


def load_state(home):
    return home.read_json(STATE_FILE, {'items': {}, 'last_success': None, 'journal': None, 'conflicts': [], 'project': None})


def run_preview(home, api, resolutions=None, coverage=None):
    plan, state = home.load_plan(), load_state(home)
    try:
        snapshot = api.snapshot()
    except GitHubUnavailable as error:
        return {'status': 'unavailable', 'message': str(error), 'target': api.identity(), 'last_successful_sync': state.get('last_success')}
    result = dict(preview(plan, state, snapshot, resolutions), coverage=coverage, last_successful_sync=state.get('last_success'))
    if state.get('journal'):
        result.update(status='interrupted', ready_to_apply=False, converged=False,
                      message='An earlier sync was interrupted; run it again with --resume before a new apply.')
    return result


def _binding(plan, api):
    return {'plan_revision': plan.get('revision', 0), 'plan_digest': digest(plan), 'target': api.identity()}


def apply(home, api, token, resolutions=None, approved_by=None):
    """Apply exactly the reviewed preview, with the named human's approval. Conflicts refuse the whole apply."""
    with home.lock():
        plan, state = home.load_plan(), load_state(home)
        if state.get('journal'):
            raise PlannerError('An earlier sync was interrupted; resume it with --resume before a new apply.')
        if approved_by not in plan['project'].get('humans', []):
            raise PlannerError(f"Writing to GitHub needs the explicit approval of {' or '.join(plan['project'].get('humans', []))} "
                               'for this exact preview: add --approved-by NAME only after that person approves it.')
        try:
            snapshot = api.snapshot()
        except GitHubUnavailable as error:
            return {'status': 'unavailable', 'message': str(error), 'target': api.identity(), 'last_successful_sync': state.get('last_success')}
        result = preview(plan, state, snapshot, resolutions)
        if result['token'] != token:
            raise PlannerError('The plan, GitHub, the target or the resolutions changed since that preview; nothing was written. Preview again.')
        if result['conflicts']:
            raise PlannerError(f"{len(result['conflicts'])} unresolved conflict(s) block this sync. Nothing was written, and the last verified sync "
                               f"({state.get('last_success') or 'never'}) is unchanged. Resolve each with --resolve ITEM:FIELD=local|remote "
                               '(or on GitHub for duplicate or missing issues), then preview again.')
        state['journal'] = dict(_binding(plan, api), token=token, operations=result['operations'], next=0, pending=None,
                                adoptions=result['adoptions'], approval={'by': approved_by, 'at': now()}, started=now())
        home.write_json(STATE_FILE, state)
        return _run(home, api, state)


def resume(home, api):
    """Continue an interrupted apply, but only for the same reviewed plan and the same repository and Project."""
    with home.lock():
        state, plan = load_state(home), home.load_plan()
        journal = state.get('journal')
        if not journal:
            raise PlannerError('There is no interrupted sync to resume.')
        current = _binding(plan, api)
        changed = [what for what, same in (
            (f"the plan (revision {journal['plan_revision']} → {current['plan_revision']})", journal['plan_digest'] == current['plan_digest']),
            (f"the GitHub target ({journal['target']} → {current['target']})", journal['target'] == current['target'])) if not same]
        if changed:
            return {'status': 'stale', 'completed': journal['next'], 'total': len(journal['operations']), 'last_successful_sync': state.get('last_success'),
                    'message': f"Resume stopped before replaying any write: {' and '.join(changed)} changed since the reviewed preview. "
                               'Run sync --abandon to set the interrupted sync aside (writes that reached GitHub are found again by their '
                               'markers, so nothing is duplicated), then preview again and approve the new preview.'}
        return _run(home, api, state)


def verify_only(home, api):
    """Read GitHub back without writing. Record it as verified only if it already matches the plan exactly."""
    with home.lock():
        plan, state = home.load_plan(), load_state(home)
        if state.get('journal'):
            raise PlannerError('An interrupted sync is pending; resume or abandon it before verifying.')
        try:
            snapshot = api.snapshot()
        except GitHubUnavailable as error:
            return {'status': 'unavailable', 'message': str(error), 'target': api.identity(), 'last_successful_sync': state.get('last_success')}
        result, want = preview(plan, state, snapshot), desired(plan)
        problems = verify(want, snapshot)
        clean = not problems and not result['operations'] and not result['conflicts'] and not result['adoptions']
        if clean:
            for name, record in remote_records(snapshot)[0].items():
                if name in want:
                    state['items'][name] = {'issue': record['number'], 'url': record['url'], 'base': {k: record[k] for k in KEYS}}
            state.update(project=snapshot.get('project'), conflicts=[], last_success=now())
            state.setdefault('history', []).append({'token': None, 'approved_by': None, 'at': now(), 'status': 'verified by read-only readback'})
            state['history'] = state['history'][-20:]
            home.write_json(STATE_FILE, state)
        return {'status': 'verified' if clean else 'not converged', 'readback_problems': problems, 'pending_operations': len(result['operations']),
                'conflicts': result['conflicts'], 'converged': clean, 'last_successful_sync': state.get('last_success'),
                'links': links(plan, state), 'target': result['target'],
                'message': None if clean else 'GitHub does not match the plan yet; preview, approve and apply first. Nothing was recorded.'}


def abandon(home):
    with home.lock():
        state = load_state(home)
        if state.get('journal'):
            state.setdefault('abandoned', []).append(dict(state['journal'], abandoned=now()))
            state['abandoned'] = state['abandoned'][-5:]
        state['journal'] = None
        home.write_json(STATE_FILE, state)
        return {'status': 'abandoned', 'last_successful_sync': state.get('last_success'),
                'message': 'Journal set aside. A fresh preview finds created issues by their markers, so nothing is duplicated.'}


def _find(snapshot, name):
    return remote_records(snapshot)[0].get(name)


def _satisfied(operation, snapshot):
    kind = operation['op']
    if kind == 'create_project':
        return bool(snapshot.get('project'))
    if kind == 'create_field':
        return operation['field'] in (snapshot.get('project') or {}).get('fields', [])
    record = _find(snapshot, operation['item'])
    if kind == 'create_issue':
        return record is not None
    if kind == 'add_item':
        return bool(record and record['in_project'])
    return bool(record and record[operation['field']] == operation['value'])


def _execute(api, operation, snapshot):
    kind, record = operation['op'], _find(snapshot, operation.get('item', ''))
    if kind == 'create_project':
        return api.create_project()
    if kind == 'create_field':
        return api.create_field(operation['field'])
    if kind == 'create_issue':
        return api.create_issue(operation['title'], operation['body'])
    if record is None:
        raise PlannerError(f"Issue for {operation['item']} is not on GitHub; preview again.")
    if kind == 'add_item':
        return api.add_item(record['number'])
    if kind == 'update_issue':
        return api.update_issue(record['number'], operation['field'], operation['value'])
    return api.set_field(record['number'], operation['field'], operation['value'])


def _expect(snapshot, operation, result):
    """Apply a confirmed write to the in-memory board, so later writes need no fresh read."""
    board = copy.deepcopy(snapshot)
    kind = operation['op']
    if kind == 'create_project':
        board['project'] = {'fields': []}
    elif kind == 'create_field':
        board['project'].setdefault('fields', []).append(operation['field'])
    elif kind == 'create_issue':
        created = result if isinstance(result, dict) else {'number': result, 'url': None}
        board['issues'].append({'number': created['number'], 'title': operation['title'], 'body': operation['body'], 'state': 'OPEN',
                                'url': created.get('url'), 'in_project': False, 'fields': {}})
    else:
        issue = next(i for i in board['issues'] if i['number'] == _find(board, operation['item'])['number'])
        if kind == 'add_item':
            issue['in_project'] = True
        elif kind == 'update_issue':
            issue[operation['field']] = operation['value']
        else:
            issue.setdefault('fields', {})[operation['field']] = operation['value']
    return board


def _run(home, api, state):
    """Read GitHub once, then write one journaled operation at a time; a final readback verifies them all.

    The first read covers resume: a pending write whose reply was lost is seen as already done, not repeated.
    """
    journal = state['journal']
    try:
        snapshot = api.snapshot()
        for position in range(journal['next'], len(journal['operations'])):
            operation = journal['operations'][position]
            journal['pending'] = position
            home.write_json(STATE_FILE, state)
            if not _satisfied(operation, snapshot):
                record = _find(snapshot, operation.get('item', ''))
                if 'before' in operation and record and record[operation['field']] != operation['before']:
                    return {'status': 'conflict', 'operation': operation, 'remote': record[operation['field']],
                            'last_successful_sync': state.get('last_success'),
                            'message': f"{operation['item']} {label(operation['field'])} changed on GitHub during the interrupted sync. "
                                       'Nothing was overwritten; run sync --abandon, then preview again.'}
                snapshot = _expect(snapshot, operation, _execute(api, operation, snapshot))
            journal['next'], journal['pending'] = position + 1, None
            home.write_json(STATE_FILE, state)
        snapshot = api.snapshot()
    except (GitHubUnavailable, GitHubWriteFailed) as error:
        return {'status': 'interrupted', 'message': f'{error} Run sync --resume; it reads GitHub back before any retry.',
                'pending': journal['operations'][journal['pending']] if journal['pending'] is not None else None,
                'completed': journal['next'], 'total': len(journal['operations']), 'last_successful_sync': state.get('last_success')}
    return _finish(home, state, snapshot)


def verify(want, snapshot):
    """Readback: one issue per planned item, each in the Project, every value as planned."""
    remote, duplicates, _ = remote_records(snapshot)
    problems = [f'{name}: no issue on GitHub' for name in want if name not in remote]
    problems += [f'{name}: duplicated on issues {numbers}' for name, numbers in duplicates.items()]
    for name, record in remote.items():
        if name in want:
            problems += [f"{name}: issue #{record['number']} is not in the Project"] if not record['in_project'] else []
            problems += [f'{name} {label(k)}: GitHub has {record[k]!r}' for k in KEYS if record[k] != want[name][k]]
    return problems


def _finish(home, state, snapshot):
    journal = state['journal']
    plan = home.load_plan()
    if journal['adoptions']:
        adopted = adopt(plan, journal['adoptions'])
        for change in journal['adoptions']:
            adopted.setdefault('board_changes', []).append(dict(change, at=now()))
        home.save_plan(adopted, plan.get('revision', 0))
        plan = home.load_plan()
    want, remote = desired(plan), remote_records(snapshot)[0]
    problems = verify(want, snapshot)
    for name, record in remote.items():
        if name in want:  # Only verified values become the base; a mismatch keeps the old base so it resurfaces.
            old = (state['items'].get(name) or {}).get('base') or {}
            base = {k: (record[k] if record[k] == want[name][k] else old.get(k)) for k in KEYS}
            state['items'][name] = {'issue': record['number'], 'url': record['url'], 'base': base}
    state['project'] = snapshot.get('project')
    state['journal'] = None
    second = preview(plan, state, snapshot)
    success = not problems and not second['operations'] and not second['conflicts']
    if success:
        state['last_success'] = now()
    state['conflicts'] = second['conflicts']
    state.setdefault('history', []).append({'token': journal['token'], 'approved_by': (journal.get('approval') or {}).get('by'),
                                            'at': now(), 'status': 'complete' if success else 'not converged'})
    state['history'] = state['history'][-20:]
    home.write_json(STATE_FILE, state)
    return {'status': 'complete' if success else ('conflict' if second['conflicts'] else 'unverified'),
            'operations': len(journal['operations']), 'adoptions': journal['adoptions'], 'conflicts': second['conflicts'],
            'readback_problems': problems, 'second_preview': {'operations': len(second['operations']), 'conflicts': len(second['conflicts'])},
            'converged': success, 'last_successful_sync': state.get('last_success'), 'links': links(plan, state),
            'target': {'repository': snapshot.get('repository'), 'project': snapshot.get('project')}}


def links(plan, state):
    """Direct links to the Project, the views it already has and each item's issue, plus suggested views to save."""
    project = state.get('project') or {}
    sprint = current_sprint(plan)
    return {'project': project.get('url') or (plan.get('github') or {}).get('project_url'),
            'views': [{'name': v.get('name'), 'layout': v.get('layout'), 'url': v.get('url')} for v in project.get('views', [])],
            'suggested_views': [{'name': name, 'setup': setup.format(sprint=sprint['id'] if sprint else '(none open)')}
                                for name, setup in SUGGESTED_VIEWS],
            'issues': {name: entry.get('url') for name, entry in sorted(state['items'].items())}}
