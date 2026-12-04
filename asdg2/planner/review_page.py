"""Render the sprint review page: the one evidence record the Planner keeps current from start to closure."""
from __future__ import annotations

from lifecycle import completion_findings, readiness, sprint_items


def _evidence(criterion):
    links = [f"[{e.get('kind', 'evidence')}]({e['link']}) by {e.get('owner', '?')}"
             + (f" on {e['deployed_version']}" if e.get('deployed_version') else '')
             for e in criterion.get('evidence', []) if e.get('link')]
    return '; '.join(links) or '—'


def render(plan, sprint, issues=None):
    issues = issues or {}
    owner = plan['project'].get('sprint_owner')
    open_checks = completion_findings(plan, sprint, 'ready-to-close')
    judgment = [f for f in readiness(plan, sprint, None) if not f['blocks']]
    lines = [f"# Sprint {sprint['id']} review page", '',
             f"**Sprint Goal** {sprint.get('goal')}  ",
             f"**State** {sprint['state']} · **Branch** `{sprint.get('branch')}` · **Reviewed revision** `{sprint.get('reviewed_revision') or 'not yet reviewed'}`",
             '', 'Maintained by ASFG2-07 from the plan. Specialists own the evidence linked here; the sprint owner owns every start, acceptance and closure decision.', '',
             '## Deployed versions', '']
    lines += [f"- {d['version']} ({d.get('environment', 'hosted')}): **{d.get('status')}** — {d.get('contents', '')}"
              for d in sprint.get('deployments', [])] or ['- None recorded.']
    lines += ['', '## Criteria by story', '', '| Story | Criterion | Status | Evidence | Note |', '| --- | --- | --- | --- | --- |']
    for item in sprint_items(plan, sprint):
        story = f"[{item['id']}]({issues[item['id']]})" if item['id'] in issues else item['id']
        for c in item.get('criteria', []):
            lines.append(f"| {story} | {c['id']} | {c.get('status')} | {_evidence(c)} | {c.get('scope_note', '')} |")
    lines += ['', '## Open checks and who acts next', '']
    lines += [f"- **{f['code']}** {f['message']} Next: {f['action']} (**{f['owner']}**)" for f in open_checks] or ['- None: every criterion has current pass evidence.']
    if judgment:
        lines += ['', '## For team judgment', '']
        lines += [f"- {f['message']} {f['action']}" for f in judgment]
    lines += ['', '## Artifact checklist', '', '| Artifact | Owner | Gate | Required | Link |', '| --- | --- | --- | --- | --- |']
    lines += [f"| {a.get('title', a['id'])} | {a.get('owner')} | {a.get('gate')} | {'yes' if a.get('required') else 'no'} | {a.get('link') or 'missing'} |"
              for a in sprint.get('artifacts', [])]
    lines += ['', f'## What I need from {owner}', '']
    mine = [f for f in open_checks if f['owner'] == owner]
    lines += [f"- **Please do** {f['action']}" for f in mine]
    if sprint['state'] in ('active', 'in_review', 'ready_to_close'):
        lines.append(f"- **Please decide** Close as completed only after every check above passes; or close as unfinished now, carrying the open items forward with their owners.")
    if sprint.get('closure'):
        closure = sprint['closure']
        lines += ['', '## Closure', '', f"Closed **{closure['outcome']}** by {closure['authorized_by']} at {closure['at']}: “{closure['statement']}”. Receipt: `{closure['receipt']}`."]
    return '\n'.join(lines) + '\n'
