# Sprint review page

[Source: review_page.py](review_page.py) renders the sprint's one evidence record as Markdown. [engine.py](engine.md) writes it to `review/sprint-ID.md` at start and refreshes it on every later transition and evidence change.

| Collaborator | What it supplies or receives |
| --- | --- |
| [lifecycle.py](lifecycle.md) | `completion_findings` for the open checks; `readiness` for team-judgment items |
| [engine.py](engine.md) | Saves the page and links it from the sprint's `review-page` checklist entry |

## What the page shows

The Sprint Goal, state, branch and reviewed revision; the deployed versions; and a table of every criterion by story, with status, evidence links and owners. Then come the open checks with the next action and who takes it, items for team judgment, and the artifact checklist. A closing section asks the sprint owner for what only they can do or decide, and a closed sprint shows its closure and receipt.

## Interface

`render(plan, sprint, issues=None)` returns the page. With `issues` from the last sync, each story links to its GitHub issue.

## Limits

The page is generated for reading, and is not a documentation unit under the 50-line rule. It reports what the plan records; it does not check the links.
