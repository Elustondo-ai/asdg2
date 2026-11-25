"""Tests for the workshop's change recorder, using a disposable Git repository."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'meta/tools'))
sys.path.insert(0, str(ROOT / 'asdg/scripts/lib'))
import record_change
from documentation import review_record


def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout


class RecordChangeTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='asdg-meta-record-')
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        git(self.root, 'init', '-q', '-b', 'main')
        git(self.root, 'config', 'user.name', 'Fixture')
        git(self.root, 'config', 'user.email', 'fixture@example.invalid')
        for name, text in (('asdg/docs/kept.md', 'kept\n'), ('asdg/docs/edited.md', 'before\n'),
                           ('asdg/docs/removed.md', 'gone soon\n'), ('asdg/scripts/tool.py', 'x = 1\n'),
                           ('README.md', 'workshop\n')):
            self.write(name, text)
        git(self.root, 'add', '.')
        git(self.root, 'commit', '-qm', 'baseline')

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding='utf-8')
        return path

    def receipts(self, ledger):
        return record_change.new_receipts(ledger, self.root, record_change.changed_documents(self.root),
                                          scope='fixture change', requester='Tester',
                                          recorded_at='2026-11-25T00:00:00+00:00', review_record=review_record)

    def change_everything(self):
        self.write('asdg/docs/edited.md', 'after\n')
        self.write('asdg/docs/new page.md', 'brand new\n')
        self.write('asdg/scripts/tool.py', 'x = 2\n')
        self.write('README.md', 'workshop, edited\n')
        self.write('docs/changes/note.md', 'outside the product\n')
        (self.root / 'asdg/docs/removed.md').unlink()

    def test_only_changed_or_new_product_markdown_is_selected(self):
        self.assertEqual(record_change.changed_documents(self.root), [])
        self.change_everything()
        self.assertEqual(record_change.changed_documents(self.root), ['asdg/docs/edited.md', 'asdg/docs/new page.md'])
        git(self.root, 'add', '.')  # Staged changes count the same as unstaged ones.
        self.assertEqual(record_change.changed_documents(self.root), ['asdg/docs/edited.md', 'asdg/docs/new page.md'])

    def test_receipts_bind_before_and_after_bytes_and_a_rerun_adds_nothing(self):
        self.change_everything()
        ledger = {'schema_version': 1, 'events': []}
        first = self.receipts(ledger)
        self.assertEqual([r['path'] for r in first], ['asdg/docs/edited.md', 'asdg/docs/new page.md'])
        edited, new = first
        self.assertEqual(edited['previous_state']['sha256'], record_change.hashlib.sha256(b'before\n').hexdigest())
        self.assertEqual(edited['sha256'], record_change.hashlib.sha256(b'after\n').hexdigest())
        self.assertNotIn('previous_state', new)
        self.assertEqual((edited['event'], edited['human_approval']), ('AI-MODIFIED', None))
        self.assertEqual(edited['provenance']['role_id'], 'MAINTAINER')
        ledger['events'].extend(first)
        self.assertEqual(self.receipts(ledger), [])
        self.write('asdg/docs/edited.md', 'after, again\n')
        self.assertEqual([r['path'] for r in self.receipts(ledger)], ['asdg/docs/edited.md'])

    def test_ledger_is_appended_in_its_own_format_or_left_alone(self):
        ledger = self.write('ledger.json', record_change.encode({'schema_version': 1, 'events': [{'path': 'old'}]}))
        self.assertEqual(record_change.append(ledger, [{'path': 'asdg/docs/edited.md'}]), 2)
        self.assertEqual([e['path'] for e in json.loads(ledger.read_text())['events']], ['old', 'asdg/docs/edited.md'])
        compact = json.dumps({'schema_version': 1, 'events': []})
        ledger.write_text(compact)
        with self.assertRaises(ValueError):
            record_change.append(ledger, [{'path': 'x'}])
        self.assertEqual(ledger.read_text(), compact)


if __name__ == '__main__':
    unittest.main()
