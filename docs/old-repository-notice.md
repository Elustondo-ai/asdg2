# Retiring the old repository: the notice and when to post it

ASDG was first published as `Elustondo-ai/asdg`. Its development now happens in this repository, `Elustondo-ai/asdg2`, where the methodology lives in the `asdg/` folder. The old repository's name appears in presentations, so people will still arrive there and must be told where to go.
This page holds the text to post and the conditions for posting it. Nothing has been changed in the old repository yet.

## Do not post it before these are true

- **Pablo has tried asdg2 in a sample project** and is satisfied. Until then asdg2 is work in progress.
- **The new address can be opened by the people who will follow it.** On 25 November 2026 asdg2 was private while the old repository was public, so a visitor sent to asdg2 would see "not found". Either make asdg2 public first or say in the notice how to get access.
- **Existing client projects are safe.** They were installed from the old name. The tools accept that name as a former name, so they can be updated from asdg2; one real client should be updated that way before the old repository is closed.

## The notice

Put this at the very top of the old repository's `README.md`, above everything else, and leave the rest of the file as it is:

```markdown
> **This repository has moved.**
> ASDG is now developed at https://github.com/Elustondo-ai/asdg2, where the methodology
> lives in the `asdg/` folder. This repository is kept only so that older links keep working;
> it receives no further changes.
>
> If your project already uses ASDG, nothing breaks: it can be updated from the new repository.
```

## After posting

1. Mark the old repository as archived in its GitHub settings. Archiving makes it read-only and keeps every link, commit and release reachable.
2. Do not delete it and do not rename it. Client projects record commits from it, and a deleted repository breaks links in presentations.
3. Leave its existing releases in place. New releases are published from asdg2 only.

## What stays unfinished there

The old repository still holds one branch that was never merged, `claude-team-materialization`, with a single commit of team work in the old layout. Decide whether to carry it into asdg2 before archiving.
