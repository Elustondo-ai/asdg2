# Tests for the change recorder

[Source: test_record_change.py](test_record_change.py) exercises [record_change.py](../tools/record_change.md) against a disposable Git repository. It never touches the real ledger or manifest.

| Fixture | What it supplies | What is asserted |
| --- | --- | --- |
| A small repository with product and non-product files | Edited, new, deleted and untouched files, staged and unstaged | Only changed or new Markdown under `asdg/` is selected |
| An empty ledger and the product's real `review_record` | Receipts for those files | Before and after hashes are bound, new files have no earlier state, and a second run adds nothing |
| A ledger file in the expected format, then in another | Appending | Events are appended in order; an unexpected format raises and leaves the file as it was |

Run `python3 -B -m unittest discover -s asdg2/tests -p test_record_change.py` from the repository root.
The manifest refresh and the integrity check are the product's own code and are covered by the product's tests, not here.
