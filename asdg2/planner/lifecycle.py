"""The ASFG2-07 sprint lifecycle: states, transitions and the one set of gate checks every entry point uses.

Everything here is pure: it reads a plan (and, for start and writes, runtime and Git preflight facts passed
in by the caller) and returns findings. Nothing here writes a file, so a refusal can never change state.
"""
from __future__ import annotations

import hashlib
import json

PLANNER_OWNERS = {'ASFG2-07', 'ASDG-07', '07 Planning', 'Planner'}
CLOSED = {'completed': 'closed_completed', 'unfinished': 'closed_unfinished', 'cancelled': 'closed_cancelled'}
OPEN_STATES = ('draft', 'ready', 'active', 'in_review', 'ready_to_close')
STATES = OPEN_STATES + tuple(CLOSED.values())
TRANSITIONS = {
    'ready': (('draft',), 'ready'),
    'invalidate': (('ready',), 'draft'),
    'start': (('ready',), 'active'),
    'review': (('active',), 'in_review'),
    'resume': (('in_review',), 'active'),
    'ready-to-close': (('in_review',), 'ready_to_close'),
    'reopen': (('ready_to_close',), 'in_review'),
    'close:completed': (('ready_to_close',), 'closed_completed'),
    'close:unfinished': (('active', 'in_review', 'ready_to_close'), 'closed_unfinished'),
    'close:cancelled': (('active', 'in_review', 'ready_to_close'), 'closed_cancelled'),
}
NEXT = {'draft': 'ready', 'ready': 'start', 'active': 'review',
        'in_review': 'ready-to-close', 'ready_to_close': 'close:completed'}
NEEDS_REASON = ('invalidate', 'resume', 'reopen')
CRITERION_STATUSES = ('pass', 'fail', 'unverified')


def finding(code, message, action, owner, blocks, item=None, criterion=None):
    """One observation. `blocks` names the transition it prevents; None means the team must judge it."""
    return {'code': code, 'message': message, 'action': action, 'owner': owner, 'blocks': blocks,
            'item': item, 'criterion': criterion}


def index(plan):
    return {item['id']: item for item in plan['items']}


def sprint_of(plan, sprint_id):
    found = [sprint for sprint in plan['sprints'] if sprint['id'] == sprint_id]
    return found[0] if found else None


def current_sprint(plan, sprint_id=None):
    """The named sprint, else the running one, else the next one being prepared."""
    if sprint_id:
        return sprint_of(plan, sprint_id)
    rank = {'active': 0, 'in_review': 0, 'ready_to_close': 0, 'ready': 1, 'draft': 2}
    running = sorted((s for s in plan['sprints'] if s['state'] in OPEN_STATES), key=lambda s: rank[s['state']])
    return running[0] if running else None


def sprint_items(plan, sprint):
    items = index(plan)
    return [items[name] for name in sprint.get('items', []) if name in items]


def scope_revision(plan, sprint):
    """A digest of what the human approves: goal, branch, selected work, checklist and Definition of Done."""
    scope = {'goal': sprint.get('goal'), 'branch': sprint.get('branch'), 'dod': plan.get('definition_of_done'),
             'artifacts': [{k: a.get(k) for k in ('id', 'owner', 'gate', 'required')} for a in sprint.get('artifacts', [])],
             'items': [{'id': i['id'], 'title': i.get('title'), 'owner': i.get('owner'), 'paths': i.get('paths'),
                        'depends_on': i.get('depends_on'),
                        'criteria': [{k: c.get(k) for k in ('id', 'text', 'hosted', 'human_acceptance')}
                                     for c in i.get('criteria', [])]}
                       for i in sprint_items(plan, sprint)]}
    return hashlib.sha256(json.dumps(scope, sort_keys=True).encode('utf-8')).hexdigest()[:16]


def blocker_text(plan, dependency):
    item = index(plan).get(dependency)
    if item is None:
        return dependency + ' (not in the backlog)'
    reason = item.get('blocked_reason') or 'status ' + item.get('status', 'unknown')
    return f"{dependency} ({reason})"


def open_dependencies(plan, item):
    items = index(plan)
    return [name for name in item.get('depends_on', []) if name in items and items[name].get('status') != 'done']


def readiness(plan, sprint, blocks):
    owner = plan['project'].get('sprint_owner')
    found, items = [], index(plan)
    if not (sprint.get('goal') or '').strip():
        found.append(finding('GOAL_MISSING', 'The sprint has no Sprint Goal.',
                             'Write the Sprint Goal with the sprint owner.', owner, blocks))
    if not sprint.get('items'):
        found.append(finding('NO_ITEMS', 'No backlog item is selected for the sprint.',
                             'Select the items that serve the Sprint Goal.', owner, blocks))
    for name in sprint.get('items', []):
        item = items.get(name)
        if item is None:
            found.append(finding('ITEM_UNKNOWN', f'{name} is selected but is not in the backlog.',
                                 f'Add {name} to the backlog or remove it from the sprint.', 'ASFG2-07', blocks, name))
            continue
        for key, code, what in (('criteria', 'ITEM_NO_CRITERIA', 'acceptance criteria'), ('owner', 'ITEM_NO_OWNER', 'an owner'),
                                ('paths', 'ITEM_NO_PATHS', 'the paths its work may change')):
            if not item.get(key):
                found.append(finding(code, f'{name} has no {what}.', f'Record {what} for {name}.', owner, blocks, name))
        if not (item.get('goal_link') or '').strip():
            found.append(finding('GOAL_UNLINKED', f'{name} does not say how it serves the Sprint Goal.',
                                 f'Decide with the team whether {name} belongs in this sprint.', owner, None, name))
        for dependency in item.get('depends_on', []):
            if dependency not in items:
                found.append(finding('DEPENDENCY_UNKNOWN', f'{name} depends on {dependency}, which is not in the backlog.',
                                     f'Add {dependency} to the backlog or correct the dependency.', 'ASFG2-07', blocks, name))
        for dependency in open_dependencies(plan, item):
            found.append(finding('DEPENDENCY_OPEN', f'{name} is blocked by {blocker_text(plan, dependency)}.',
                                 f'Finish {dependency} first, or let the team decide to proceed around it.',
                                 items[dependency].get('owner') or owner, None, name))
    for artifact in sprint.get('artifacts', []):
        if not artifact.get('owner'):
            found.append(finding('ARTIFACT_NO_OWNER', f"Checklist entry {artifact.get('id')} has no owner.",
                                 'Name the owner of this checklist entry.', 'ASFG2-07', blocks))
        if artifact.get('required') and artifact.get('gate') == 'ready' and not artifact.get('link'):
            found.append(finding('ARTIFACT_MISSING', f"Required pre-code artifact {artifact['id']} is not linked.",
                                 f"Link {artifact['id']} ({artifact.get('title', '')}).", artifact.get('owner'), blocks))
    if not plan.get('definition_of_done'):
        found.append(finding('DOD_UNDEFINED', 'The project has no Definition of Done.',
                             'Agree the Definition of Done before the sprint starts.', owner, blocks))
    return found


def authorization(plan, request, blocks, needs_statement=False):
    actor, humans = request.get('actor'), plan['project'].get('humans', [])
    owner = plan['project'].get('sprint_owner')
    if not actor:
        return [finding('AUTHORIZATION_MISSING', f'This transition needs a decision by {owner}.',
                        f'Ask {owner} to authorize it.', owner, blocks)]
    if actor not in humans:
        return [finding('AUTHORIZATION_NOT_HUMAN', f'{actor} cannot make this decision; it belongs to {", ".join(humans)}.',
                        f'Ask {owner} to authorize it.', owner, blocks)]
    if needs_statement and not (request.get('statement') or '').strip():
        return [finding('STATEMENT_MISSING', 'The human decision must be recorded in their own words.',
                        f"Record {actor}'s statement with the decision.", owner, blocks)]
    return []


def start_checks(plan, sprint, request, context):
    found = readiness(plan, sprint, 'start') + authorization(plan, request, 'start')
    owner, revision = plan['project'].get('sprint_owner'), scope_revision(plan, sprint)
    approvals = [a for a in sprint.get('approvals', []) if a.get('kind') == 'plan']
    if not approvals:
        found.append(finding('APPROVAL_MISSING', 'No human has approved this plan.',
                             f'Ask {owner} to approve the exact plan (scope revision {revision}).', owner, 'start'))
    elif not [a for a in approvals if a.get('scope_revision') == revision and a.get('actor') in plan['project'].get('humans', [])]:
        found.append(finding('APPROVAL_STALE', f'The plan changed after it was approved; the current scope revision is {revision}.',
                             f'Ask {owner} to approve the current plan.', owner, 'start'))
    preflight = context.get('preflight')
    if preflight is None:
        found.append(finding('PREFLIGHT_NOT_RUN', 'The branch preflight did not run.',
                             'Run the start again from the sprint repository.', 'ASFG2-07', 'start'))
    else:
        if preflight.get('dirty'):
            found.append(finding('PREFLIGHT_DIRTY', 'The working tree has uncommitted changes: ' + ', '.join(preflight['dirty'][:5]),
                                 'Commit or set aside those changes before starting.', owner, 'start'))
        if preflight.get('branch') != sprint.get('branch'):
            found.append(finding('PREFLIGHT_BRANCH', f"The checkout is on {preflight.get('branch')!r}, not the sprint branch {sprint.get('branch')!r}.",
                                 f"Switch to {sprint.get('branch')} before starting.", owner, 'start'))
    runtime = context.get('runtime') or {}
    if runtime.get('active') and runtime.get('sprint_id') != sprint['id']:
        found.append(finding('RUNTIME_BUSY', f"Sprint {runtime.get('sprint_id')} is still running.",
                             'Close that sprint first.', owner, 'start'))
    return found


def criterion_findings(plan, sprint, item, criterion, blocks):
    owner = criterion.get('owner') or item.get('owner')
    deployments = {d['version']: d for d in sprint.get('deployments', [])}
    live = [d['version'] for d in sprint.get('deployments', []) if d.get('status') == 'live']
    name, ref = criterion['id'], (item['id'], criterion['id'])
    if criterion.get('status') != 'pass':
        awaited = deployments.get(criterion.get('awaits') or '')
        if criterion.get('hosted') and awaited and awaited.get('status') != 'live':
            return [finding('HOSTED_CHECK_PENDING', f"{name} is {criterion.get('status')}: its hosted check needs {awaited['version']}, which is {awaited.get('status')}.",
                            f"Deploy {awaited['version']} ({awaited.get('contents', 'tested changes')}), then rerun the hosted check for {name}.",
                            awaited.get('owner') or owner, blocks, *ref)]
        if criterion.get('hosted'):
            return [finding('HOSTED_CHECK_PENDING', f"{name} is {criterion.get('status')}: hosted checks remain ({criterion.get('remaining', 'not run')}).",
                            f"Run the remaining hosted checks for {name} against {criterion.get('awaits') or (live[-1] if live else 'the deployed version')}.",
                            owner, blocks, *ref)]
        return [finding('CRITERION_NOT_PASS', f"{name} is {criterion.get('status')}.",
                        f'Provide pass evidence for {name}, or record why it fails.', owner, blocks, *ref)]
    evidence = criterion.get('evidence', [])
    if not evidence:
        return [finding('EVIDENCE_MISSING', f'{name} is marked pass without evidence.', f'Link the evidence for {name}.', owner, blocks, *ref)]
    found = []
    for entry in evidence:
        if not entry.get('owner') or entry['owner'] in PLANNER_OWNERS:
            found.append(finding('EVIDENCE_OWNER', f"Evidence for {name} must belong to the specialist who produced it, not {entry.get('owner') or 'nobody'}.",
                                 f'Have {owner} record that evidence.', owner, blocks, *ref))
    if criterion.get('hosted') and not [e for e in evidence if e.get('deployed_version') in live]:
        found.append(finding('HOSTED_EVIDENCE_STALE', f'The hosted evidence for {name} does not point to a live deployed version.',
                             f'Rerun the hosted check for {name} against {live[-1] if live else "the deployed version"}.', owner, blocks, *ref))
    if criterion.get('human_acceptance') and criterion.get('accepted_by') not in plan['project'].get('humans', []):
        sprint_owner = plan['project'].get('sprint_owner')
        found.append(finding('HUMAN_ACCEPTANCE_MISSING', f'{name} needs human acceptance, which is not recorded.',
                             f'Ask {sprint_owner} to try it and record acceptance.', sprint_owner, blocks, *ref))
    return found


def dod_findings(plan, item, blocks):
    if item.get('type') == 'epic':
        return []  # An epic is done through its stories.
    found = []
    for entry in plan.get('definition_of_done', []):
        if entry['id'] == 'criteria':
            continue
        records = (item.get('dod') or {}).get(entry['id']) or []
        if not [r for r in records if r.get('link') and r.get('owner') and r['owner'] not in PLANNER_OWNERS]:
            claim = 'is marked done but fails' if item.get('status') == 'done' else 'does not yet meet'
            found.append(finding('DOD_FAIL', f"{item['id']} {claim} the Definition of Done: no {entry['id']} evidence ({entry['text']}).",
                                 f"Have {item.get('owner')} link the {entry['id']} evidence for {item['id']}.", item.get('owner'), blocks, item['id']))
    return found


def item_done_findings(plan, sprint, item, blocks='done'):
    """What stops one item from being Done; used by the board sync and by completion."""
    found = [f for c in item.get('criteria', []) for f in criterion_findings(plan, sprint, item, c, blocks)]
    found += [finding('DEPENDENCY_OPEN', f"{item['id']} is blocked by {blocker_text(plan, d)}.", f'Finish {d} first.',
                      index(plan)[d].get('owner'), blocks, item['id']) for d in open_dependencies(plan, item)]
    return found + dod_findings(plan, item, blocks)


def completion_findings(plan, sprint, blocks):
    found = []
    for item in sprint_items(plan, sprint):
        found += [f for c in item.get('criteria', []) for f in criterion_findings(plan, sprint, item, c, blocks)]
        found += dod_findings(plan, item, blocks)
    for artifact in sprint.get('artifacts', []):
        if artifact.get('required') and artifact.get('gate') in ('ready', 'review', 'close') and not artifact.get('link'):
            found.append(finding('ARTIFACT_MISSING', f"Required artifact {artifact['id']} is not linked.",
                                 f"Link {artifact['id']} ({artifact.get('title', '')}).", artifact.get('owner'), blocks))
    return found


def unfinished(plan, sprint):
    return [i for i in sprint_items(plan, sprint)
            if i.get('status') != 'done' or any(c.get('status') != 'pass' for c in i.get('criteria', []))]


def check(plan, sprint_id, event, request=None, context=None):
    """Evaluate one requested transition. Returns the decision; never changes anything."""
    request, context = request or {}, context or {}
    sprint = sprint_of(plan, sprint_id)
    owner = plan['project'].get('sprint_owner')
    if sprint is None:
        return {'event': event, 'sprint': sprint_id, 'allowed': False, 'from': None, 'to': None,
                'findings': [finding('SPRINT_UNKNOWN', f'Sprint {sprint_id} is not in the plan.', 'Name an existing sprint.', 'ASFG2-07', event)]}
    if event not in TRANSITIONS:
        raise ValueError('Unknown transition: ' + event)
    sources, target = TRANSITIONS[event]
    state, found = sprint['state'], []
    if state not in sources:
        hint = ' Completed closure needs Ready to close, which needs every criterion to pass.' if event == 'close:completed' else ''
        found.append(finding('WRONG_STATE', f"Sprint {sprint_id} is {state}; {event} needs {' or '.join(sources)}.{hint}",
                             'Resolve the findings below first.' if state in OPEN_STATES else 'No transition leaves a closed sprint.', owner, event))
    if event in NEEDS_REASON and not (request.get('reason') or '').strip():
        found.append(finding('REASON_MISSING', f'{event} needs a recorded reason.', 'Give the reason.', request.get('actor') or owner, event))
    if event == 'ready':
        found += readiness(plan, sprint, event)
    elif event == 'start':
        found += start_checks(plan, sprint, request, context)
    elif event == 'review':
        if not request.get('revision'):
            found.append(finding('REVISION_MISSING', 'The reviewed revision is not recorded.', 'Name the commit that was reviewed.', 'ASFG2-07', event))
        for item in sprint_items(plan, sprint):
            for c in item.get('criteria', []):
                if c.get('status') not in CRITERION_STATUSES:
                    found.append(finding('CRITERION_UNASSESSED', f"{c['id']} is not assessed as pass, fail or unverified.",
                                         f"Assess {c['id']}.", c.get('owner') or item.get('owner'), event, item['id'], c['id']))
    elif event in ('ready-to-close', 'close:completed'):
        found += completion_findings(plan, sprint, event)
        if event == 'close:completed':
            found += authorization(plan, request, event, needs_statement=True)
    elif event in ('close:unfinished', 'close:cancelled'):
        found += authorization(plan, request, event, needs_statement=True)
        carry = request.get('carry_forward') or {}
        for item in unfinished(plan, sprint) if event == 'close:unfinished' else []:
            if not (carry.get(item['id']) or item.get('owner')):
                found.append(finding('CARRY_FORWARD_OWNER_MISSING', f"{item['id']} is unfinished and has no carry-forward owner.",
                                     f"Name who carries {item['id']} forward.", owner, event, item['id']))
    blocking = [f for f in found if f['blocks']]
    return {'event': event, 'sprint': sprint_id, 'from': state, 'to': target, 'allowed': not blocking,
            'findings': found, 'scope_revision': scope_revision(plan, sprint)}


def check_write(plan, runtime, path, item_id):
    """May this path be changed now, for this work item? Same answer for the CLI, the hook and the API."""
    owner = plan['project'].get('sprint_owner')
    deny = lambda code, message, action, who=owner: {'allowed': False, 'path': path, 'item': item_id,  # noqa: E731
                                                       'findings': [finding(code, message, action, who, 'write', item_id)]}
    if not runtime.get('active'):
        return deny('NO_ACTIVE_SPRINT', 'No sprint is running, so no implementation write is authorized.', 'Start a sprint through the Planner.')
    sprint = sprint_of(plan, runtime.get('sprint_id'))
    if sprint is None or sprint['state'] != 'active':
        state = sprint['state'] if sprint else 'missing'
        return deny('SPRINT_NOT_ACTIVE', f"Sprint {runtime.get('sprint_id')} is {state}; writes need an active sprint.",
                    'Resume the sprint (in review to active) with a recorded reason.' if state == 'in_review' else 'Ask the Planner for the sprint state.')
    items = sprint_items(plan, sprint)
    covering = [i['id'] for i in items if in_paths(path, i.get('paths', []))]
    if not item_id:
        hint = f" It lies within the paths of {', '.join(covering)}." if covering else ''
        return deny('WORK_ITEM_MISSING', f'No work item was named for {path}.{hint} A permitted path does not say which story a change advances.',
                    'Name the authorized work item for this change.')
    item = index(plan).get(item_id)
    if item is None or item_id not in sprint.get('items', []):
        return deny('WORK_ITEM_NOT_IN_SPRINT', f'{item_id} is not selected in sprint {sprint["id"]}.', 'Choose an item from the Sprint Backlog, or ask the sprint owner to change scope.')
    if item.get('status') == 'done':
        return deny('WORK_ITEM_DONE', f'{item_id} is already done.', 'Reopen it through the Planner if more work is needed.')
    if not in_paths(path, item.get('paths', [])):
        return deny('PATH_OUT_OF_SCOPE', f"{path} is outside {item_id}'s paths ({', '.join(item.get('paths', []))}).", 'Change scope through the Planner first.')
    blocked = open_dependencies(plan, item)
    if blocked:
        return deny('DEPENDENCY_OPEN', f"{item_id} is blocked by {', '.join(blocker_text(plan, d) for d in blocked)}.",
                    f'Finish {blocked[0]} first.', index(plan)[blocked[0]].get('owner'))
    return {'allowed': True, 'path': path, 'item': item_id, 'findings': [],
            'reason': f"{path} advances {item_id}: {item.get('goal_link') or item.get('title')}"}


def in_paths(path, paths):
    return any(path == p or (p.endswith('/') and path.startswith(p)) for p in paths)
