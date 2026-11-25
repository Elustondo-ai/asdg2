# Record a workshop change

[Source: record_change.py](record_change.py) makes the product consistent after a finished change. The [`asdg-meta-record-change`](../skills/asdg-meta-record-change/SKILL.md) skill says when to run it.

| Collaborator | What it supplies or receives |
| --- | --- |
| Git | Which product Markdown files differ from `HEAD`, and their committed bytes |
| The product's `documentation.review_record` | The receipt format, binding the bytes before and after |
| The review ledger, `asdg/00-governance/types/document-reviews.json` | Receives the new receipts, appended |
| The product's `build_distribution.refresh_manifest` and `check.py` | Record the current bytes, then confirm integrity |

## Interface

`python3 meta/tools/record_change.py --scope "one sentence" [--requester NAME] [--dry-run] [--skip-manifest]`

- `changed_documents(root)` returns changed or new `.md` paths under `asdg/`, staged or not. Deleted files and files outside the product are left out.
- `new_receipts(ledger, root, paths, ...)` builds a receipt for each document whose current bytes are not in the ledger yet, so a second run adds nothing.
- `append(ledger_path, receipts)` appends and returns the new event count.
- `main()` prints each recorded path and returns the integrity check's exit code.

## Effects and failures

With `--dry-run` it writes nothing. Otherwise it changes two product files: the ledger and `asdg/metadata/MANIFEST.json`.
It refuses to write a ledger whose formatting it cannot reproduce exactly, and raises `ValueError` instead of rewriting the file. Receipts carry `MAINTAINER` as the acting party and never record approval.
Tests are described in [the test companion](../tests/test_record_change.md).
