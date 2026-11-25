"""Record a finished workshop change to the product: exact-hash receipts, then a fresh manifest."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRODUCT = 'asdg'
LEDGER = 'asdg/00-governance/types/document-reviews.json'
AUTHORITY = 'Workshop maintenance; no ASDG role applies in the workshop'


def changed_documents(root: Path) -> list[str]:
    """Product Markdown files that differ from HEAD or are new. Deleted files need no receipt."""
    listing = subprocess.run(['git', '-C', str(root), 'status', '--porcelain', '-z', '--untracked-files=all',
                              '--', PRODUCT], capture_output=True, check=True).stdout.decode()
    entries, found, index = listing.split('\0'), set(), 0
    while index < len(entries):
        entry = entries[index]
        index += 1
        if not entry:
            continue
        status, path = entry[:2], entry[3:]
        if status[0] in 'RC':  # A rename or copy is followed by its original path.
            index += 1
        if 'D' not in status and path.endswith('.md') and (root / path).is_file():
            found.add(path)
    return sorted(found)


def head_bytes(root: Path, path: str) -> bytes | None:
    """The committed bytes of a path, or None when it is new."""
    result = subprocess.run(['git', '-C', str(root), 'show', 'HEAD:' + path], capture_output=True)
    return result.stdout if result.returncode == 0 else None


def new_receipts(ledger: dict, root: Path, paths: list[str], *, scope: str, requester: str,
                 recorded_at: str, review_record) -> list[dict]:
    """Receipts for documents whose current bytes the ledger does not hold yet, so a rerun adds nothing."""
    known = {(event.get('path'), event.get('sha256')) for event in ledger['events']}
    receipts = []
    for path in paths:
        after = (root / path).read_bytes()
        if (path, hashlib.sha256(after).hexdigest()) not in known:
            receipts.append(review_record(path, head_bytes(root, path), after, recorded_at, role_id='MAINTAINER',
                                          requester=requester, scope=scope, authority=AUTHORITY))
    return receipts


def encode(ledger: dict) -> str:
    return json.dumps(ledger, indent=2, ensure_ascii=False) + '\n'


def append(ledger_path: Path, receipts: list[dict]) -> int:
    """Append only. Refuse a ledger whose formatting this cannot reproduce, rather than rewrite it."""
    original = ledger_path.read_text(encoding='utf-8')
    ledger = json.loads(original)
    if encode(ledger) != original:
        raise ValueError('The review ledger is not in the expected format; nothing was written.')
    ledger['events'].extend(receipts)
    ledger_path.write_text(encode(ledger), encoding='utf-8')
    return len(ledger['events'])


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', required=True, help='one sentence saying what the change is')
    parser.add_argument('--requester', default='Pablo', help='the person who asked for the change')
    parser.add_argument('--dry-run', action='store_true', help='list what would be recorded; write nothing')
    parser.add_argument('--skip-manifest', action='store_true', help='append receipts but leave the manifest')
    args = parser.parse_args(argv)
    sys.path[:0] = [str(ROOT / PRODUCT / 'scripts'), str(ROOT / PRODUCT / 'scripts/lib')]
    from documentation import review_record
    ledger_path = ROOT / LEDGER
    ledger = json.loads(ledger_path.read_text(encoding='utf-8'))
    now = datetime.datetime.now(datetime.timezone.utc).isoformat()
    receipts = new_receipts(ledger, ROOT, changed_documents(ROOT), scope=args.scope, requester=args.requester,
                            recorded_at=now, review_record=review_record)
    for receipt in receipts:
        print(('would record ' if args.dry_run else 'recorded ') + receipt['path'])
    if args.dry_run:
        print(f'{len(receipts)} receipt(s) would be appended; nothing was written.')
        return 0
    if receipts:
        print(f'{len(receipts)} receipt(s) appended; the ledger now holds {append(ledger_path, receipts)} events.')
    else:
        print('No changed product document needs a receipt.')
    if args.skip_manifest:
        return 0
    from build_distribution import refresh_manifest
    refresh_manifest(ROOT / PRODUCT)
    print('Manifest refreshed. This records content, not approval.')
    return subprocess.run([sys.executable, str(ROOT / PRODUCT / 'scripts/check.py'), '--integrity']).returncode


if __name__ == '__main__':
    raise SystemExit(main())
