# One shared rule for the Claude bridge in setup and push-replace

The first test in a real project showed that setup (`init`) and `push-replace` disagreed about `CLAUDE.md`. Pablo's decision: both commands must ask the same code what the integration files should be, so they cannot disagree, and `push-replace` keeps its exact plan.
This record covers the first place where that was applied, the Claude bridge, and the test that now guards the whole agreement.

```mermaid
flowchart LR
    R["One rule in cli_clients:<br/>where the bridge goes, its exact text,<br/>and when it is needed"]
    R --> I["Setup (init)<br/>first install, gentle preview"]
    R --> P["push-replace<br/>exact plan, backup, verify"]
    I --> C["The same CLAUDE.md"]
    P --> C
```

*Both commands read the rule from one place, so they produce the same file.*

## What was wrong

| | Setup did | push-replace did |
| --- | --- | --- |
| Is the bridge needed? | Only when an existing `CLAUDE.md`, here or in a parent folder, would make Claude skip `AGENTS.md` | Always |
| Where in an existing `CLAUDE.md`? | At the top | At the end |
| After the other command ran | Refused to run, calling the block "edited, moved or duplicated" | Added the file setup had left out |

The second row was the serious one: on a project that already had a `CLAUDE.md`, running `push-replace` and then setup stopped setup with a conflict.

## The rule now

- **A selected Claude integration always gets the bridge.** The result no longer depends on files in parent folders, which `push-replace` could not bind into its plan anyway.
- **A new bridge goes first**, one blank line above whatever the file already held.
- **An import the developer wrote is left alone**, and no second one is added.
- **Setup accepts the exact block wherever it sits**, so projects where an earlier `push-replace` wrote it at the end keep working.

## What was checked

| Check | Result |
| --- | --- |
| New test: after setup, `push-replace` proposes only its own records, in both orders and with existing Claude instructions | Passes; fails without the change |
| A fresh project that already had a `CLAUDE.md`: setup, then a `push-replace` preview | Bridge placed above the team's notes; the preview proposes two records and nothing else |
| `push-replace` preview on `agentic-sandbox` | No conflicts; it proposes the files of this commit and no change to `CLAUDE.md` |
| Full test suite on commit `1ece281` | 394 run, none failed, 14 skipped |

## What this does not cover

- **Only the Claude bridge is shared so far.** The other integration files are still described twice, once in each command. The new test would catch a disagreement there, but it does not remove the duplication.
- **A project set up for Claude before this change may have no `CLAUDE.md`.** Its status now reports the Claude integration as damaged until setup is run again.
- **Still untested:** an agent session in a real project.
