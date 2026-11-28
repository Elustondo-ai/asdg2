# A regression test for the update path after a template change

Pablo asked for a plan to re-implement ASDG installation and client setup. While preparing it, Claude reproduced a defect in the documented update path, and a design review by ChatGPT asked that the reproduction become the first regression test, before any redesign. Pablo passed that review on as the go-ahead.

## The defect

The [Update skill](../../asdg/skills/asdg-update/SKILL.md) updates a client in two steps: `upgrade` brings the new `asdg/` files, then the client's own `init` refreshes its skill adapters.
When the new package changes a single skill template, the first step succeeds without conflict and the second refuses to run. `verify` then fails on that skill's two adapters, and `push-replace` reports them as unknown collisions, so no command returns the client to a verified state.
No local edit is needed: one upstream template change is enough. It was first reproduced in a scratch client installed from commit `edcee44` with both integrations.

The first failing command, run in the client, and its output:

```text
python3 asdg/scripts/cli.py init --dry-run --json
{"error": "Refusing to overwrite existing file: <client>/.claude/skills/asdg-help/SKILL.md", "operation": "init"}
```

## What changed

- **`asdg/tests/test_sync.py`** gains two helpers and two tests. The helpers install the real package A with both clients, verify it, then commit package B, which changes only the `asdg-help` template.
- **`test_one_template_change_upgrades_without_conflict`** guards that fixture: `upgrade` changes exactly the template and the manifest, without conflict. It passes.
- **`test_documented_update_refreshes_adapters_after_one_template_change`** runs the two documented steps and requires both `asdg-help` adapters to hold B's rendering, `verify` to pass and a second preview of each step to plan no writes. It fails at the first refresh step and is marked as an expected failure, so the suite stays usable and the fix will show up as an unexpected success.
- **`asdg/tests/test_sync.md`**, the companion page, describes both tests and the defect.
- No engine code changed. Committed as `7d10031`; the fix is recorded in [one update path](2026-11-28-single-update-path.md).

## What was checked

| Check | Result |
| --- | --- |
| The two new tests | Fixture test passes; the update test fails as expected at `init --dry-run` with the error above |
| The update test with its marker switched off | Fails at that step with that output |
| Product suite | 416 run, none failed, 8 skipped, 1 expected failure |
| Workshop suite | 7 run, none failed |
| `check.py` references and Python 3.9 syntax | Pass |
| Integrity after recording | Pass; one receipt appended for `test_sync.md`, manifest refreshed |

The last record had 414 run and 14 skipped. Skips depend on what the machine has installed: this container has `jsonschema` and `python-pptx`, so seven tests ran that would otherwise skip, and lacks the `openspec` command, which adds one skip.

## Not done

- **The fix.** It is the next step in the plan: one update that refreshes `asdg/` and the adapters together, and recovers a client already stranded this way.
- **Further tests the review asked for:** keeping an edited adapter whose template did not change; a conflict, with the client left untouched, when the edited adapter is the one B changes; a legacy client stranded by the old path recovering.
- **Interim advice.** Until the fix, `push-replace` from the workshop can update a client, but it overwrites genuine edits to files ASDG owns. Use it only when its preview shows that every replacement is intended.
- No real client was examined for this state, and nothing was committed or pushed.
