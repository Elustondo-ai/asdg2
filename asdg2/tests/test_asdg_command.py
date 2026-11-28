"""The developer's asdg command, end to end: install once, adopt one chosen project, update it."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CANONICAL = 'https://github.com/Elustondo-ai/asdg2.git'  # The name init requires; no network is used.
GIT_USER = ['-c', 'user.name=Developer', '-c', 'user.email=developer@example.invalid']


def run(*args, cwd=None, env=None, stdin=''):
    return subprocess.run([str(arg) for arg in args], cwd=cwd, env=env, input=stdin,
                          capture_output=True, text=True, timeout=300)


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in root.rglob('*')
            if p.is_file() and '.git' not in p.relative_to(root).parts}


def stage(destination):
    """A committed copy of this worktree as it is now, with the canonical origin: what a fresh clone holds."""
    run('git', 'clone', '-q', ROOT, destination)
    listed = run('git', '-C', ROOT, 'ls-files', '-co', '--exclude-standard', '-z').stdout.split('\0')
    for name in filter(None, listed):
        source, target = ROOT / name, destination / name
        if source.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
        elif target.exists():
            target.unlink()
    run(sys.executable, '-B', destination / 'asdg/scripts/build_distribution.py', '--refresh-manifest',
        '--output', destination.parent / 'build')
    run('git', '-C', destination, 'add', '-A')
    run('git', *GIT_USER, '-C', destination, 'commit', '-qm', 'staged worktree')
    run('git', '-C', destination, 'remote', 'set-url', 'origin', CANONICAL)


class AsdgCommandTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temporary = tempfile.TemporaryDirectory(prefix='asdg2-command-')
        cls.workshop = Path(cls.temporary.name).resolve() / 'asdg2'
        stage(cls.workshop)

    @classmethod
    def tearDownClass(cls):
        cls.temporary.cleanup()

    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asdg2-home-')
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.env = {'HOME': str(self.home), 'SHELL': '/bin/bash',
                    'PATH': f'{Path(sys.executable).parent}:/usr/bin:/bin'}  # A fresh shell: ~/.local/bin is not on it.
        self.asdg = self.home / '.local/bin/asdg'

    def install(self, *args):
        result = run('sh', self.workshop / 'install.sh', *args, cwd=self.workshop, env=self.env)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        return result.stdout

    def project(self, name):
        root = self.home / 'projects' / name
        root.mkdir(parents=True)
        (root / 'app.py').write_text(f'print("{name}")\n')
        run('git', 'init', '-q', root)
        run('git', '-C', root, 'add', '-A')
        run('git', *GIT_USER, '-C', root, 'commit', '-qm', 'start')
        return root

    def asdg_in(self, root, *args, stdin='', code=0):
        result = run(self.asdg, *args, cwd=root, env=self.env, stdin=stdin)
        self.assertEqual(result.returncode, code, ' '.join(args) + '\n' + result.stdout + result.stderr)
        return result.stdout + result.stderr

    def test_install_writes_the_command_and_user_config_and_explains_path(self):
        output = self.install()
        self.assertTrue(self.asdg.is_file() and self.asdg.stat().st_mode & 0o111)
        config = json.loads((self.home / '.config/asdg/config.json').read_text())
        self.assertEqual(config['workshop'], str(self.workshop))
        self.assertIn('export PATH="$HOME/.local/bin:$PATH"', output)
        self.assertFalse((self.home / '.bashrc').exists())  # Not asked, so not edited.
        self.install('--yes')
        self.install('--yes')
        self.assertEqual((self.home / '.bashrc').read_text().count('export PATH="$HOME/.local/bin:$PATH"'), 1)
        version = self.asdg_in(self.home, '--version')  # From outside the workshop.
        self.assertIn(f'from {self.workshop} at ', version)

    def test_readme_flow_adopts_one_chosen_project_then_updates_it(self):
        self.install()
        chosen, other = self.project('my-app'), self.project('other-app')
        untouched = tree(other)
        output = self.asdg_in(chosen, 'init', stdin='1\ny\n')  # Claude Code, then yes.
        for expected in ('Which coding agent', 'will add these files', 'ASDG structure verified', '/asdg-status'):
            self.assertIn(expected, output)
        self.assertTrue((chosen / '.claude/skills/asdg-status/SKILL.md').is_file())
        self.assertFalse((chosen / '.agents').exists())
        self.assertIn('ALL GOOD!', self.asdg_in(chosen, 'verify'))
        self.assertEqual(tree(other), untouched)
        self.asdg_in(other, 'status', code=1)
        self.assertIn('already uses ASDG', self.asdg_in(chosen, 'init'))
        first = self.asdg_in(chosen, 'update', '--yes')
        self.assertIn('record of what is installed', first)
        self.assertIn('Already up to date', self.asdg_in(chosen, 'update'))
        self.assertEqual(tree(other), untouched)

    def test_declining_init_changes_nothing(self):
        self.install()
        chosen = self.project('my-app')
        before = tree(chosen)
        output = self.asdg_in(chosen, 'init', '--client', 'codex', stdin='n\n', code=1)
        self.assertIn('Nothing changed.', output)
        self.assertEqual(tree(chosen), before)

    def test_missing_or_old_python_prints_setup_instructions(self):
        tools = self.home / 'tools'
        tools.mkdir()
        for name in ('git', 'dirname', 'uname'):
            (tools / name).symlink_to(shutil.which(name))
        env = dict(self.env, PATH=str(tools))
        for python in (None, 'old'):
            if python:  # A python3 that fails the version check, as Python 3.8 would.
                (tools / 'python3').write_text('#!/bin/sh\nexit 1\n')
                (tools / 'python3').chmod(0o755)
            result = run('/bin/sh', self.workshop / 'install.sh', cwd=self.workshop, env=env)
            self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
            self.assertIn('ASDG needs Python 3.9 or newer', result.stdout)
            self.assertIn('sudo apt install python3' if sys.platform != 'darwin' else 'brew install python@3.12', result.stdout)
        self.assertFalse(self.asdg.exists())

    def test_the_workshop_and_projects_without_asdg_are_refused(self):
        self.install()
        self.assertIn('workshop itself', self.asdg_in(self.workshop, 'init', '--client', 'claude', code=1))
        plain = self.project('plain')
        self.assertIn('asdg init first', self.asdg_in(plain, 'update', code=1))
        self.assertIn('inside the Git project', self.asdg_in(self.home, 'init', code=1))


if __name__ == '__main__':
    unittest.main()
