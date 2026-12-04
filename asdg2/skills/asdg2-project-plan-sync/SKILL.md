---
name: asdg2-project-plan-sync
description: Show the workshop plan in a real GitHub Project and its Issues through ASFG2-07. Previews the exact changes, writes only after the human approves that preview, then reads GitHub back and verifies.
disable-model-invocation: true
---

# ASDG2: Project Plan Sync

ASFG2-07 owns this procedure; read [its contract](../../agents/asfg2-planner.md). Run it in the workshop repository only when a person types `/asdg2-project-plan-sync`. Every step goes through one entry point, `python3 asdg2/planner/cli.py`, on the workshop plan in `docs/planning/planner/`. Add `--home DIR` only if the person names another plan. The [sync guide](../../planner/github_sync.md) explains the rules.

## 1. Settle the target

- If the command came with `OWNER/REPO` and a Project URL, record them: `python3 asdg2/planner/cli.py sync-target --repository OWNER/REPO --project URL`. If a different target is already recorded, show both and add `--replace` only when the person confirms the change. Replacing sets the old target's sync state aside, so the next preview starts fresh.
- With no arguments, use the recorded target. If none is recorded, stop and ask the person to run `/asdg2-project-plan-sync OWNER/REPO https://github.com/orgs/OWNER/projects/N`.
- Never create a Project or a repository; the person designates both.

## 2. Preview

Run `python3 asdg2/planner/cli.py sync --github live` and show its output unchanged. It covers the repository, the Project, the planned creates and updates, any unresolved conflicts, planning files missing from the plan, and the plan token.

- **Unavailable** (exit 4): report the message and the last verified sync. Suggest `gh auth status`, which must show the `repo` and `project` scopes. Write nothing.
- **Conflicts**: explain each one with its choices. Resolve them only as the person decides, passing the same `--resolve ITEM:FIELD=local|remote` options to both preview and apply.
- **Interrupted**: go to step 4 before any new apply.

## 3. Ask, then apply exactly what was approved

Ask: "Reply `apply <token>` to write exactly this preview to GitHub." Only that reply from the person, with the same token, approves the write. Anything else means no write; preview again if anything has changed.
Then run `python3 asdg2/planner/cli.py sync --github live --apply --plan <token> --approved-by <their name>`.

## 4. Report, resume or stop

- **complete**: give the Project link, its views and each issue link. Report readback problems 0, a second preview of 0 operations and 0 conflicts, and the time of the last verified sync.
- **interrupted** (exit 4): run `python3 asdg2/planner/cli.py sync --github live --resume`. It reads GitHub back before any retry, so a write that landed is not repeated.
- **stale**: the plan or the target changed after approval. Explain which, then ask before running `sync --github live --abandon`. Then preview again and ask for approval again.
- **conflict** or **unverified**: show the readback problems and the conflicts, and never call the sync successful. Preview again. If that fresh preview shows 0 operations and 0 conflicts, run `python3 asdg2/planner/cli.py sync --github live --verify`: a read-only readback that records the sync as verified only when GitHub already matches the plan.

Close by running the preview once more and reporting its operations and conflicts. Zero and zero means GitHub matches the plan.

## Rules

- Pass `--approved-by` only after the person has approved that exact token in this conversation.
- The Planner never deletes an issue, never creates a Project, and shows an item as Done only when its evidence gate passes.
- For Scrum advice and lifecycle transitions, use `/asdg2-planner`.
