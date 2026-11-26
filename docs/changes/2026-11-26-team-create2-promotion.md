# Promote the Copilot Team create2 workflow

Pablo asked to promote the working `asdg-team-create2` skill from the Alice.Good.Meetings client into the canonical ASDG workshop.
The client trial had created and verified an independent Team 3 with one coordinator and twelve specialist chats.

## What changed

- Added the canonical Team create2 workflow, native session protocol, activation prompts and acceptance scenarios.
- Added the Copilot discovery adapter and OpenAI metadata; the adapter supports human and agent invocation while remaining setup-only.
- Registered the skill in package metadata, Help, the skill index, session policy and the shared runtime contract.
- Updated the distribution Help test to recognize skill names containing digits and kept its companion description current.
- Preserved the existing Create team, Claude Team create, Team members create and Project Plan Sync commands.

The caller remains unchanged during this workflow. The new coordinator is promoted to an independent top-level team, and each specialist is created and moved by its returned native chat ID.
Titles and native topology are verified separately; activation acknowledgments, pending states and delivery receipts are not inferred from idle status.

## Verification

- Product suite: 414 tests ran, 0 failed, 14 skipped.
- Workshop suite: 7 tests ran, 0 failed.
- Portable integrity and delivered hashes pass after recording the change.
- Exact-hash product receipts and `asdg/metadata/MANIFEST.json` were refreshed by the standard workshop tool.
- Diff whitespace and Python diagnostics reported no errors.

## Limits

The live client evidence covers a fresh top-level caller and a complete Team 3 topology with confirmed role receipts.
The nested-caller and full recovery/failure matrix still require live acceptance runs.
Native handoff delivery, runtime enforcement and human approval remain separate from source and test success.
No commit or push was made.
