#!/usr/bin/env python3
"""The developer's `asdg` command: adopt and update ASDG in a chosen project from this workshop checkout.

`init` and `update` run the workshop's own engine against the current Git project; every other command
runs that project's installed CLI. Nothing here writes project files itself.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_WORKSHOP = Path(__file__).resolve().parents[2]
CHOICES = {'1': 'claude', '2': 'codex', '3': 'both'}
NAMES = {'claude': 'Claude Code', 'codex': 'Codex', 'both': 'Claude Code and Codex'}
FOLDERS = {'asdg': 'the methodology: roles, skills and scripts', '.asdg': "this project's ASDG state",
           '.claude': 'Claude Code skills', '.agents': 'Codex skills', '.codex': 'Codex role agents and hooks',
           'docs/asdg': 'one introduction per stage, for your project documents', 'logs': 'activity log folder'}
ROOT_FILES = {'AGENTS.md': 'instructions every agent reads first', 'CLAUDE.md': 'makes Claude Code read AGENTS.md',
              '.gitignore': "keeps ASDG's logs and caches out of Git"}
RECORDS = ('.asdg/installation-ownership.json', 'asdg/metadata/sync-state.json', 'asdg/metadata/build.json')


class Failure(Exception):
    """A problem the developer can fix; printed without a traceback."""


def git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def config_path(env=os.environ) -> Path:
    base = env.get('XDG_CONFIG_HOME') or str(Path(env.get('HOME') or '~').expanduser() / '.config')
    return Path(base) / 'asdg' / 'config.json'


def workshop(env=os.environ) -> Path:
    """The canonical checkout named in user-level configuration; ASDG_WORKSHOP overrides it."""
    named = env.get('ASDG_WORKSHOP')
    if not named:
        try:
            named = json.loads(config_path(env).read_text(encoding='utf-8'))['workshop']
        except (OSError, ValueError, KeyError, TypeError):
            named = None
    root = Path(named).expanduser().resolve() if named else DEFAULT_WORKSHOP
    if not (root / 'asdg/scripts/cli.py').is_file() or not (root / 'asdg2').is_dir():
        raise Failure(f'No asdg2 checkout at {root}. Run ./install.sh again from your asdg2 checkout.')
    return root


def release(root: Path) -> str:
    return json.loads((root / 'asdg/metadata/distribution.json').read_text(encoding='utf-8'))['version']


def project_root(source: Path) -> Path:
    found = git(Path.cwd(), 'rev-parse', '--show-toplevel')
    if not found:
        raise Failure('Run this inside the Git project that should use ASDG (cd into it first).')
    root = Path(found).resolve()
    if root == source or source in root.parents or root in source.parents:
        raise Failure('This is the asdg2 workshop itself. cd into the project that should use ASDG.')
    return root


def engine(source: Path, script: str, *args):
    """Run the workshop's own entry point; its JSON report is on stdout, an error on stderr."""
    result = subprocess.run([sys.executable, '-B', str(source / 'asdg/scripts' / script), *map(str, args), '--json'],
                            capture_output=True, text=True)
    report = json.loads(result.stdout) if result.stdout.strip() else None
    if report is None:
        try:
            message = json.loads(result.stderr.strip().splitlines()[-1])['error']
        except (ValueError, KeyError, IndexError, TypeError):
            message = result.stderr.strip() or 'no output'
        raise Failure('ASDG stopped: ' + message)
    return result.returncode, report


def ask(question: str) -> str:
    try:
        return input(question).strip()
    except EOFError:
        raise Failure('No answer given; nothing changed.') from None


def confirm(question: str, assume: bool) -> bool:
    if assume:
        print(question + ' yes (--yes)')
        return True
    return ask(question + ' [y/N] ').lower() in ('y', 'yes')


def choose_client() -> str:
    print('Which coding agent will you use in this project?')
    for key, name in CHOICES.items():
        print(f'  {key}) {NAMES[name]}')
    while True:
        answer = ask('Choose 1, 2 or 3: ')
        if answer in CHOICES:
            return CHOICES[answer]
        if answer in NAMES:
            return answer
        print('Please type 1, 2 or 3.')


def save_plan(report: dict, name: str) -> Path:
    handle, path = tempfile.mkstemp(prefix=f'asdg-{name}-plan-', suffix='.json')
    with os.fdopen(handle, 'w', encoding='utf-8') as file:
        json.dump(report, file, indent=2)
    return Path(path)


def verify(root: Path) -> None:
    result = subprocess.run([sys.executable, '-B', str(root / 'asdg/scripts/cli.py'), 'verify'],
                            cwd=root, capture_output=True, text=True)
    print((result.stdout + result.stderr).strip())
    if result.returncode:
        raise Failure('Verification failed; see above.')


def show_init(report: dict, root: Path) -> None:
    added = [row['path'] for row in report['files'] if row['action'] == 'added']
    changed = [row for row in report['files'] if row['action'] == 'modified']
    print(f"\nASDG {report['source']['version']} will add these files to {root}:")
    folders = {}
    for path in added:
        top = 'docs/asdg' if path.startswith('docs/asdg/') else path.split('/', 1)[0] if '/' in path else ''
        folders.setdefault(top, []).append(path)
    for top in sorted(folders, key=lambda name: (name == '', name)):
        if top:
            count = len(folders[top])
            print(f"  {top + '/':<12} {count:>4} new file{'s' if count != 1 else ' '}  {FOLDERS.get(top, '')}")
    for path in sorted(folders.get('', [])):
        print(f"  {path:<12}    new file   {ROOT_FILES.get(path, '')}")
    for row in changed:
        print(f"  {row['path']:<12}    changed    {ROOT_FILES.get(row['path'], '')}:")
        for line in row.get('diff', '').splitlines()[2:]:
            print('      ' + line)
    print('Your own files are not touched.')


def init(args) -> int:
    source = workshop()
    root = project_root(source)
    if (root / '.asdg/project.json').exists():
        print(f'{root} already uses ASDG. To bring it up to date, run: asdg update')
        return 0
    if git(source, 'status', '--porcelain', '--', 'asdg'):
        raise Failure(f'The workshop at {source} has uncommitted changes in asdg/. Commit or discard them first.')
    client = args.client or choose_client()
    commit = git(source, 'rev-parse', 'HEAD')
    print(f'Preparing ASDG {release(source)} for {NAMES[client]} in {root} ...')
    options = ['--source', source, '--commit', commit, '--target', root, '--client', client]
    _, report = engine(source, 'init.py', *options, '--dry-run')
    show_init(report, root)
    print('Every file, hash and diff is in ' + str(save_plan(report, 'init')))
    if not confirm('\nApply this plan?', args.yes):
        print('Nothing changed.')
        return 1
    engine(source, 'init.py', *options, '--apply', '--plan', report['plan'])
    print()
    verify(root)
    print(f'\nASDG is installed in {root}.\n\nStart your first ASDG session:')
    if client in ('claude', 'both'):
        print(f'  Claude Code:  cd {root} && claude')
        print('                then type /asdg-status')
    if client in ('codex', 'both'):
        print(f'  Codex:        cd {root} && codex')
        print('                then type $asdg-create-team to create the thirteen role chats, then $asdg-status')
        print("                Codex asks you to review ASDG's hooks; trust them with /hooks if you agree.")
    print('\nCommit the new files when you are ready:  git add -A && git commit -m "Adopt ASDG"')
    print('Later, run asdg update in this project to bring in a newer ASDG.')
    return 0


def update(args) -> int:
    source = workshop()
    root = project_root(source)
    if not (root / '.asdg/project.json').exists():
        raise Failure(f'{root} does not use ASDG yet. Run asdg init first.')
    if not git(root, 'rev-parse', '--verify', '-q', 'HEAD'):
        raise Failure('Commit this project at least once before updating:  git add -A && git commit')
    head = git(source, 'rev-parse', '--short', 'HEAD')
    print(f'Checking {root} against ASDG {release(source)} from {source} at {head} ...')
    code, report = engine(source, 'cli.py', 'update', '--source', source, '--target', root, '--dry-run')
    if report['conflicts']:
        print('\nThe update stops here; nothing changed. Resolve these first:')
        for item in report['conflicts']:
            print('  - ' + item)
        return 1
    if report['unchanged']:
        print(f'Already up to date with ASDG {release(source)} at {head}.')
        print(f'For a newer ASDG, first run:  git -C {source} pull')
        return 0
    paths = [(change['path'], change) for change in report['changes']]
    records = [path for path, _ in paths if path in RECORDS]
    other = [(path, change) for path, change in paths if path not in RECORDS]
    if other:
        print('\nThese files will change:')
        for path, change in other:
            action = 'delete' if change['after_sha256'] is None else 'add' if change['before_sha256'] is None else 'update'
            print(f'  {action:<7} {path}')
    else:
        print('\nNo methodology or adapter changes since this project was set up.')
    if records:
        print(f"ASDG will {'update' if other else 'add'} its record of what is installed: " + ', '.join(records))
    if report['audit_intent']['events']:
        print('Changed documents are logged in .asdg/document-reviews.json; no approval is recorded.')
    for path in report['kept_local']:
        print(f'  kept    {path}  (your edit; its upstream version is unchanged)')
    print('Every change is in ' + str(save_plan(report, 'update')))
    if not confirm('\nApply this update?', args.yes):
        print('Nothing changed.')
        return 1
    engine(source, 'cli.py', 'update', '--source', source, '--target', root, '--apply', '--plan', report['plan_id'])
    print()
    verify(root)
    print('\nUpdated. Review and commit the changes when you are ready:  git add -A && git commit -m "Update ASDG"')
    return 0


def version() -> int:
    source = workshop()
    commit = git(source, 'log', '-1', '--format=%h %cs') or 'unknown commit'
    dirty = ' (uncommitted changes in asdg/)' if git(source, 'status', '--porcelain', '--', 'asdg') else ''
    print(f'asdg {release(source)} from {source} at {commit}{dirty}')
    return 0


def delegate(argv) -> int:
    """Any other command runs the current project's own installed CLI, which may differ from the workshop's."""
    found = git(Path.cwd(), 'rev-parse', '--show-toplevel')
    cli = Path(found) / 'asdg/scripts/cli.py' if found else None
    if not cli or not cli.is_file() or not (Path(found) / '.asdg/project.json').is_file():
        raise Failure(f"'asdg {argv[0]}' runs inside a project that uses ASDG. Run asdg init there first, or asdg help.")
    return subprocess.run([sys.executable, '-B', str(cli), *argv], cwd=found).returncode


HELP = '''usage: asdg <command>

  asdg --version   show which ASDG this command installs, and from where
  asdg init        adopt ASDG in the current Git project (asks which agent you use)
  asdg update      bring the current project up to date with the workshop's ASDG
  asdg <other>     run the project's own ASDG command, e.g. asdg status, asdg verify

init and update show their plan and ask before changing anything; --yes answers for you.'''


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    try:
        if not argv or argv[0] in ('help', '-h', '--help'):
            print(HELP)
            return 0
        if argv[0] in ('--version', '-V', 'version'):
            return version()
        if argv[0] in ('init', 'update'):
            parser = argparse.ArgumentParser(prog='asdg ' + argv[0])
            if argv[0] == 'init':
                parser.add_argument('--client', choices=tuple(NAMES), help='claude, codex or both; asked when omitted')
            parser.add_argument('--yes', action='store_true', help='apply the shown plan without asking')
            args = parser.parse_args(argv[1:])
            return init(args) if argv[0] == 'init' else update(args)
        return delegate(argv)
    except Failure as exc:
        print('asdg: ' + str(exc), file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\nStopped; nothing more was changed.', file=sys.stderr)
        return 130


if __name__ == '__main__':
    sys.exit(main())
