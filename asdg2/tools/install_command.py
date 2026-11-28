#!/usr/bin/env python3
"""Install the developer's `asdg` command from this asdg2 checkout: a launcher on PATH and a user-level config.

Run by ../../install.sh after it has found a suitable Python. Nothing is built: `asdg init` installs
straight from this verified checkout. Only files in the developer's home folder are written.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

WORKSHOP = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from asdg_command import config_path  # noqa: E402  one definition of where the configuration lives


def on_path(folder: Path, env) -> bool:
    return any(entry and Path(entry).expanduser().resolve() == folder.resolve()
               for entry in env.get('PATH', '').split(os.pathsep))


def choose_bin(home: Path, env, requested=None) -> Path:
    if requested:
        return Path(requested).expanduser().resolve()
    for candidate in (home / '.local/bin', home / 'bin'):
        if on_path(candidate, env):
            return candidate
    return home / '.local/bin'


def startup_file(home: Path, env) -> Path:
    shell = Path(env.get('SHELL', '')).name
    if shell == 'zsh':
        return home / '.zshrc'
    if shell == 'bash':
        return home / ('.bash_profile' if sys.platform == 'darwin' else '.bashrc')
    return home / '.profile'


def launcher(python: str) -> str:
    target = WORKSHOP / 'asdg2/tools/asdg_command.py'
    return ('#!/bin/sh\n# Installed by asdg2/install.sh; run it again after moving the checkout.\n'
            f'exec {shlex.quote(python)} -B {shlex.quote(str(target))} "$@"\n')


def integrity() -> str | None:
    """The checkout's package must match its manifest; init then installs it straight from Git."""
    result = subprocess.run([sys.executable, '-B', str(WORKSHOP / 'asdg/scripts/check.py'), '--integrity'],
                            capture_output=True, text=True)
    return None if result.returncode == 0 else (result.stdout + result.stderr).strip()


def main(argv=None, env=os.environ) -> int:
    parser = argparse.ArgumentParser(prog='install.sh', description=__doc__)
    parser.add_argument('--python', default=sys.executable, help='interpreter the asdg command will use')
    parser.add_argument('--bin-dir', help='folder for the asdg command; default ~/.local/bin')
    parser.add_argument('--yes', action='store_true', help='add that folder to PATH in your shell startup file without asking')
    args = parser.parse_args(argv)
    home = Path(env.get('HOME') or '~').expanduser()
    print(f'Installing the asdg command from {WORKSHOP}')
    print(f'Python: {args.python} ({sys.version.split()[0]})')
    if sys.version_info < (3, 11):
        try:
            import tomli  # noqa: F401
        except ImportError:
            print('Note: asdg update in a Codex project needs Python 3.11 or newer (or: python3 -m pip install tomli).')
    if not (WORKSHOP / '.git').exists():
        print('This folder is not a Git clone of asdg2. Clone it with git and run ./install.sh there.', file=sys.stderr)
        return 1
    problem = integrity()
    if problem:
        print('This checkout does not match its own manifest, so asdg init would refuse it:\n' + problem, file=sys.stderr)
        print('Use a clean clone, or run: git status', file=sys.stderr)
        return 1
    print('Checkout verified: package files match their manifest.')
    folder = choose_bin(home, env, args.bin_dir)
    folder.mkdir(parents=True, exist_ok=True)
    command = folder / 'asdg'
    command.write_text(launcher(args.python), encoding='utf-8')
    command.chmod(0o755)
    config = config_path(env)
    config.parent.mkdir(parents=True, exist_ok=True)
    config.write_text(json.dumps({'schema_version': 1, 'workshop': str(WORKSHOP), 'python': args.python},
                                 indent=2) + '\n', encoding='utf-8')
    print(f'Installed {command}')
    print(f'Recorded this checkout in {config}')
    if not on_path(folder, env):
        shown = '$HOME/' + folder.relative_to(home).as_posix() if folder.is_relative_to(home) else str(folder)
        line = f'export PATH="{shown}:$PATH"'
        rc = startup_file(home, env)
        present = rc.is_file() and line in rc.read_text(encoding='utf-8', errors='replace')
        print(f'\n{folder} is not on your PATH yet.')
        if not present and (args.yes or (sys.stdin.isatty() and input(f'Add it to {rc} now? [Y/n] ').strip().lower() in ('', 'y', 'yes'))):
            with open(rc, 'a', encoding='utf-8') as handle:
                handle.write(f'\n# Added by asdg2 install.sh\n{line}\n')
            present = True
            print(f'Added to {rc}.')
        if present:
            print('New terminals will find asdg. In this terminal, run:\n  ' + line)
        else:
            print(f'Add this line to {rc}, then open a new terminal:\n  {line}')
    print('\nDone. Check it with:  asdg --version')
    return 0


if __name__ == '__main__':
    sys.exit(main())
