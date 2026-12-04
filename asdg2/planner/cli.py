#!/usr/bin/env python3
"""ASFG2-07 Planner: the normal entry point for status, transitions, write checks and GitHub sync.

Exit codes: 0 done or allowed, 2 the request could not be carried out, 3 refused by a gate (state unchanged),
4 GitHub unavailable, interrupted or changed during sync.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import advice  # noqa: E402
import engine  # noqa: E402
import github_sync  # noqa: E402
from lifecycle import check_write  # noqa: E402
from store import Home, PlannerError, now  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_HOME = ROOT / 'docs/planning/planner'


def git(repo, *args):
    result = subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def preflight(repo, home):
    """Branch and clean-tree facts for start; the Planner's own home folder does not count as dirty."""
    if git(repo, 'rev-parse', '--show-toplevel') is None:
        return None
    try:
        own = home.root.relative_to(Path(git(repo, 'rev-parse', '--show-toplevel')).resolve()).as_posix() + '/'
    except ValueError:
        own = None
    lines = (git(repo, 'status', '--porcelain', '--untracked-files=all') or '').splitlines()
    dirty = [line[3:] for line in lines if not (own and line[3:].startswith(own))]
    return {'branch': git(repo, 'symbolic-ref', '--quiet', '--short', 'HEAD'), 'dirty': dirty, 'head': git(repo, 'rev-parse', 'HEAD')}


def coverage(plan, repo):
    sources = plan['project'].get('backlog_sources', [])
    files = sorted(p.relative_to(repo).as_posix() for folder in sources for p in (repo / folder).glob('*.md'))
    known = {i.get('source', '').split('#')[0] for i in plan['items']} | set(plan.get('references', []))
    return {'checked': sources, 'files': len(files), 'uncovered': [f for f in files if f not in known]}


def github(spec, plan):
    """The fixture named on the command line, or the live target recorded in plan.json."""
    if spec and spec.startswith('fixture:'):
        from github_fixture import FixtureGitHub
        return FixtureGitHub(spec.split(':', 1)[1])
    if spec != 'live':
        raise PlannerError('--github takes live or fixture:PATH.')
    target = plan.get('github') or {}
    if not target.get('repository') or not target.get('project_url'):
        raise PlannerError('No GitHub target is recorded for this plan. Record it once with:\n'
                           '  python3 asdg2/planner/cli.py sync-target --repository OWNER/REPO --project https://github.com/orgs/OWNER/projects/N\n'
                           'or pass them to /asdg2-project-plan-sync OWNER/REPO PROJECT_URL.')
    from github_live import LiveGitHub
    return LiveGitHub(target['repository'], target['project_url'])


def set_target(home, repository, project, replace):
    """Record the exact repository and Project that live sync may write to; a different target needs --replace."""
    from github_live import parse_target
    try:
        target = parse_target(repository, project)
    except ValueError as error:
        raise PlannerError(str(error)) from None
    with home.lock():
        plan = home.load_plan()
        current = plan.setdefault('github', {})
        if github_sync.load_state(home).get('journal'):
            raise PlannerError('An interrupted sync is pending for the current target; resume or abandon it first.')
        recorded = (current.get('repository'), current.get('project_url'))
        wanted = (target['repository'], target['project'])
        if recorded == wanted:
            return {'status': 'unchanged', 'target': {'repository': wanted[0], 'project': wanted[1]}}
        if all(recorded) and not replace:
            raise PlannerError(f'This plan already syncs to {recorded[0]} and {recorded[1]}. Pass --replace only if the sprint owner chose a new target.')
        state = github_sync.load_state(home)
        archived = bool(state.get('items') or state.get('last_success'))
        if archived:  # Issue numbers and bases belong to the old target; keep them as history and start fresh.
            state.setdefault('previous_targets', []).append({'repository': recorded[0], 'project': recorded[1], 'items': state['items'],
                                                             'last_success': state.get('last_success'), 'replaced': now()})
            state.update(items={}, last_success=None, conflicts=[], project=None)
            home.write_json(github_sync.STATE_FILE, state)
        current.update(repository=wanted[0], project_url=wanted[1])
        home.save_plan(plan, plan.get('revision', 0))
        return {'status': 'recorded', 'target': {'repository': wanted[0], 'project': wanted[1]}, 'previous': list(recorded),
                'previous_sync_set_aside': archived}


def issues(home):
    return {name: entry.get('url') for name, entry in github_sync.load_state(home)['items'].items() if entry.get('url')}


def emit(args, value, text):
    print(json.dumps(value, indent=2, ensure_ascii=False) if args.json else text)


def parser():
    top = argparse.ArgumentParser(prog='planner', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    top.add_argument('--home', default=str(DEFAULT_HOME), help='planning home holding plan.json (default: the workshop backlog)')
    top.add_argument('--repo', default=str(ROOT), help='Git checkout for preflight, revisions and backlog coverage')
    top.add_argument('--json', action='store_true', help='print the result as JSON')
    commands = top.add_subparsers(dest='command', required=True)
    commands.add_parser('status', help='goal, phase, work, blockers and the next action').add_argument('--sprint')
    commands.add_parser('backlog', help='the ordered Product Backlog and planning-folder coverage')
    move = commands.add_parser('transition', help='request a lifecycle transition through its gate')
    move.add_argument('event', choices=['ready', 'invalidate', 'start', 'review', 'resume', 'ready-to-close', 'reopen', 'close'])
    move.add_argument('--sprint', required=True)
    for name in ('actor', 'reason', 'statement', 'revision'):
        move.add_argument('--' + name)
    move.add_argument('--outcome', choices=['completed', 'unfinished', 'cancelled'])
    move.add_argument('--carry', action='append', default=[], metavar='ITEM=OWNER', help='carry-forward owner for an unfinished item')
    approve = commands.add_parser('approve', help='record a human approval of the exact current plan')
    approve.add_argument('--sprint', required=True)
    approve.add_argument('--actor', required=True)
    approve.add_argument('--statement', default='')
    evidence = commands.add_parser('evidence', help='a specialist records evidence it owns for one criterion')
    for name in ('item', 'criterion', 'status', 'owner'):
        evidence.add_argument('--' + name, required=True)
    for name in ('link', 'kind', 'deployed-version', 'revision'):
        evidence.add_argument('--' + name)
    write = commands.add_parser('check-write', help='may this path be changed now, for this work item?')
    write.add_argument('--path', required=True)
    write.add_argument('--item')
    hook = commands.add_parser('hook', help='PreToolUse adapter: reads the tool event on stdin; exit 2 denies')
    hook.add_argument('--item', help='work item; defaults to ASFG2_WORK_ITEM')
    sync = commands.add_parser('sync', help='preview, apply or resume the GitHub Project and Issues sync')
    sync.add_argument('--github', required=True, help='live (the target recorded with sync-target) or fixture:PATH')
    sync.add_argument('--apply', action='store_true')
    sync.add_argument('--plan', help='the token from the preview being applied')
    sync.add_argument('--approved-by', help='the human who approved that exact preview')
    sync.add_argument('--resume', action='store_true')
    sync.add_argument('--abandon', action='store_true')
    sync.add_argument('--verify', action='store_true', help='read GitHub back; record it as verified only if it already matches the plan')
    sync.add_argument('--resolve', action='append', default=[], metavar='ITEM:FIELD=local|remote')
    commands.add_parser('links', help='direct links to the Project, its views and each issue')
    target = commands.add_parser('sync-target', help='record the GitHub repository and Project that live sync uses')
    target.add_argument('--repository', required=True, help='OWNER/REPO that holds the Issues')
    target.add_argument('--project', required=True, help='the Project URL, https://github.com/orgs/OWNER/projects/N')
    target.add_argument('--replace', action='store_true', help='change an already recorded target')
    return top


def run(args, home, repo):
    if args.command in ('status', 'backlog'):
        plan = home.load_plan()
        report = advice.status(plan, None if args.command == 'backlog' else args.sprint, home.load_runtime(),
                               issues(home), coverage(plan, repo))
        if args.command == 'backlog' and report.get('sprint') is not None:
            report = advice.backlog_status(plan, issues(home), coverage(plan, repo))
        return 0, report, advice.render(report)
    if args.command == 'transition':
        request = {'actor': args.actor, 'reason': args.reason, 'statement': args.statement, 'outcome': args.outcome,
                   'revision': args.revision or (git(repo, 'rev-parse', 'HEAD') if args.event == 'review' else None),
                   'carry_forward': dict(entry.split('=', 1) for entry in args.carry)}
        facts = preflight(repo, home) if args.event == 'start' else None
        result = engine.transition(home, args.sprint, args.event, request, facts)
        result['sprint'] = args.sprint
        return (3 if result['status'] == 'refused' else 0), result, advice.render_decision(result)
    if args.command == 'approve':
        result = dict(engine.approve(home, args.sprint, args.actor, args.statement), sprint=args.sprint)
        return (3 if result['status'] == 'refused' else 0), result, advice.render_decision(result)
    if args.command == 'evidence':
        details = {k: v for k, v in {'kind': args.kind, 'deployed_version': args.deployed_version, 'revision': args.revision}.items() if v}
        result = engine.record_evidence(home, args.item, args.criterion, args.status, args.owner, args.link, **details)
        return (3 if result['status'] == 'refused' else 0), result, advice.render_decision(dict(result, event='evidence'))
    if args.command in ('check-write', 'hook'):
        path, item = args.path if args.command == 'check-write' else None, args.item
        if args.command == 'hook':
            import os
            event = json.loads(sys.stdin.read() or '{}')
            tool = event.get('tool_input') or {}
            path = tool.get('file_path') or tool.get('notebook_path') or tool.get('path')
            item = item or os.environ.get('ASFG2_WORK_ITEM')
            if not path:
                return 0, {'allowed': True, 'reason': 'No file path in this tool call.'}, ''
        candidate = Path(path)
        if candidate.is_absolute():
            try:
                path = candidate.resolve().relative_to(repo).as_posix()
            except ValueError:
                path = candidate.as_posix()
        decision = check_write(home.load_plan(), home.load_runtime(), path, item)
        text = ('ALLOWED: ' + decision['reason']) if decision['allowed'] else \
            'REFUSED: ' + ' '.join(f"{f['code']}: {f['message']} Remedy: {f['action']} (owner: {f['owner']})" for f in decision['findings'])
        if args.command == 'hook':
            if not decision['allowed']:
                print(text, file=sys.stderr)
            return (0 if decision['allowed'] else 2), decision, ''
        return (0 if decision['allowed'] else 3), decision, text
    if args.command == 'links':
        result = github_sync.links(home.load_plan(), github_sync.load_state(home))
        return 0, result, json.dumps(result, indent=2)
    if args.command == 'sync-target':
        result = set_target(home, args.repository, args.project, args.replace)
        note = ' The previous target\'s sync state was set aside; the next preview starts fresh.' if result.get('previous_sync_set_aside') else ''
        return 0, result, f"GitHub target {result['status']}: Issues in {result['target']['repository']}, Project {result['target']['project']}.{note}"
    plan = home.load_plan()
    api = github(args.github, plan)
    resolutions = dict(entry.rsplit('=', 1) for entry in args.resolve)
    if args.abandon:
        result = github_sync.abandon(home)
    elif args.verify:
        result = github_sync.verify_only(home, api)
    elif args.resume:
        result = github_sync.resume(home, api)
    elif args.apply:
        if not args.plan:
            raise PlannerError('--apply needs --plan TOKEN from the preview that was approved.')
        result = github_sync.apply(home, api, args.plan, resolutions, args.approved_by)
    else:
        result = github_sync.run_preview(home, api, resolutions, coverage(plan, repo))
    code = 4 if result['status'] in ('unavailable', 'interrupted', 'conflict', 'stale', 'unverified', 'not converged') else 0
    return code, result, render_sync(result, args)


def _target(result):
    target = result.get('target') or {}
    project = target.get('project') or {}
    if isinstance(project, dict):
        name = f"{project.get('title') or 'Project'} (#{project.get('number')}) {project.get('url')}" if project.get('url') else 'not found'
    else:
        name = project
    return [f"Repository for Issues: {target.get('repository')}", f'Project: {name}']


def _changes(operations):
    lines, fields = [], [o['field'] for o in operations if o['op'] == 'create_field']
    if any(o['op'] == 'create_project' for o in operations):
        lines.append('  Create the Project (fixture only)')
    if fields:
        lines.append('  Create Project fields: ' + ', '.join(github_sync.label(f) for f in fields))
    created = [o for o in operations if o['op'] == 'create_issue']
    if created:
        lines.append(f'  Create {len(created)} issue(s):')
        lines += [f"    + {o['item']}: {o['title']}" for o in created]
    added = [o['item'] for o in operations if o['op'] == 'add_item']
    if added:
        lines.append(f"  Add {len(added)} issue(s) to the Project: {', '.join(added)}")
    updates = {}
    for o in operations:
        if o['op'] in ('update_issue', 'set_field'):
            text = 'body (regenerated from the plan)' if o['field'] == 'body' else f"{github_sync.label(o['field'])} {o['before']!r} → {o['value']!r}"
            updates.setdefault(o['item'], []).append(text)
    if updates:
        lines.append(f'  Update {len(updates)} issue(s):')
        lines += [f"    ~ {name}: " + '; '.join(texts) for name, texts in updates.items()]
    return lines


def render_sync(result, args=None):
    status = result['status']
    lines = [f'GitHub sync: {status}' + (f" — {result['message']}" if result.get('message') else '')]
    if result.get('target'):
        lines += _target(result)
    if status in ('preview', 'interrupted') and 'token' in result:
        lines.append(f"Planned operations: {len(result['operations'])} · unresolved conflicts: {len(result['conflicts'])}"
                     + (' · converged: nothing to do' if result.get('converged') else ''))
        lines += _changes(result['operations'])
        lines += [f"  Adopt from GitHub: {a['item']} {github_sync.label(a['field'])} = {a['value']!r} ({a['by']})" for a in result.get('adoptions', [])]
    if isinstance(result.get('operations'), int):
        lines.append(f"Applied {result['operations']} operation(s). Readback problems: {len(result['readback_problems'])}. "
                     f"Second preview: {result['second_preview']['operations']} operation(s), {result['second_preview']['conflicts']} conflict(s). "
                     f"Converged: {'yes' if result['converged'] else 'no'}.")
        lines += [f'  readback: {problem}' for problem in result['readback_problems']]
        lines += [f"  adopted from GitHub: {a['item']} {github_sync.label(a['field'])} = {a['value']!r}" for a in result.get('adoptions', [])]
    if 'pending_operations' in result:
        lines.append(f"Read-only readback: problems {len(result['readback_problems'])}; pending operations {result['pending_operations']}; "
                     f"conflicts {len(result['conflicts'])}. Recorded as verified: {'yes' if result['converged'] else 'no'}.")
        lines += [f'  readback: {problem}' for problem in result['readback_problems']]
    for c in result.get('conflicts', []):
        fix = ' or '.join(f"--resolve {c['item']}:{c['field']}={choice}" for choice in c.get('resolve', [])) or 'fix it on GitHub'
        lines.append(f"  CONFLICT {c['kind']}: {c['message']} Resolve with {fix}")
    coverage = result.get('coverage')
    if coverage:
        missing = coverage['uncovered']
        lines.append(f"Planning files checked in {', '.join(coverage['checked'])}: {coverage['files']}; missing from the plan: "
                     + (', '.join(missing) if missing else 'none'))
    if result.get('orphans'):
        lines.append(f"  Open issues marked for items not in this plan (left alone): {', '.join(result['orphans'])}")
    if result.get('retired'):
        lines.append(f"  {result['retired']} closed issue(s) outside the Project carry markers from other plans; ignored.")
    if result.get('pending'):
        lines.append(f"  pending: {result['pending']['op']} {result['pending'].get('item', '')} ({result['completed']}/{result['total']} done)")
    if status in ('stale',):
        lines.append(f"  {result['completed']}/{result['total']} operations had completed before the interruption.")
    if 'last_successful_sync' in result:
        lines.append(f"Last verified sync: {result.get('last_successful_sync') or 'never'}")
    if status == 'preview' and result.get('operations') and result.get('ready_to_apply'):
        source = getattr(args, 'github', 'live') if args else 'live'
        lines.append(f"To apply exactly this preview, after the sprint owner approves it:\n  python3 asdg2/planner/cli.py sync --github {source} --apply --plan {result['token']} --approved-by NAME")
    elif status == 'preview' and result.get('conflicts'):
        lines.append('Apply is refused until every conflict above is resolved and a fresh preview is approved.')
    links = result.get('links')
    if links:
        lines.append(f"Project: {links['project']}")
        lines += [f"  view {v['name']} ({v['layout']}): {v['url']}" for v in links['views']]
        lines += [f"  suggested view {v['name']}: {v['setup']}" for v in links['suggested_views']]
        lines += [f"  issue {name}: {url}" for name, url in links['issues'].items()]
    return '\n'.join(lines)


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        home, repo = Home(args.home), Path(args.repo).resolve()
        code, value, text = run(args, home, repo)
    except PlannerError as error:
        print(json.dumps({'error': str(error)}) if args.json else f'Planner: {error}', file=sys.stderr)
        return 4 if isinstance(error, engine.Interrupted) else 2
    if text or args.json:
        emit(args, value, text)
    return code


if __name__ == '__main__':
    raise SystemExit(main())
