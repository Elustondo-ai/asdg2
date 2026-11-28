# The developer's asdg command

[Source: asdg_command.py](asdg_command.py) is what `asdg` runs once [install.sh](install_command.md) has put it on the PATH. A developer uses it in their own projects; it never acts on this workshop.

| Collaborator | What it supplies or receives |
| --- | --- |
| `~/.config/asdg/config.json` | The workshop checkout to install from; `ASDG_WORKSHOP` overrides it, and this file's own checkout is the fallback |
| The workshop's `asdg/scripts/init.py` | The one install engine, run as a verified clone at the workshop's `HEAD` |
| The workshop's `asdg/scripts/cli.py update` | The one update engine, with the workshop as its source |
| The project's `asdg/scripts/cli.py` | `verify` after each change, and every command this file does not handle |

## Interface

- `asdg --version` prints the release, the workshop path and its commit, and flags uncommitted changes in its `asdg/`.
- `asdg init [--client claude|codex|both] [--yes]` targets the current Git project. It asks for the client when none is given, summarizes the engine's preview by folder with diffs of changed files, and saves the full plan to a temporary file. It applies that exact plan after a yes, runs the project's `verify`, and prints how to start the first session in each chosen client. A project that already uses ASDG is pointed to `asdg update`.
- `asdg update [--yes]` previews the update from the workshop. It lists changed files, ASDG's own records, kept local edits and the review log, then applies and verifies. It stops, changing nothing, on any conflict, and says "Already up to date" when there is nothing to do.
- `asdg <anything else>` runs the current project's installed CLI, which may be a different version from the workshop's.

## Effects and failures

The command writes no project file itself: every write is the engine's, inside its plan, backups and verification. Only the saved plan files are its own, in the system temporary folder.
`Failure` covers what a developer can fix: not inside a Git project, inside the workshop, a dirty workshop `asdg/`, a project without commits or without ASDG, and the engine's own refusals, which are printed as-is. Exit status is 0 on success, 1 when stopped or declined.
The project's installed revision and clients stay in the project (`.asdg/` and `asdg/metadata/`); only the workshop's path is machine-specific. Tests are in [the test companion](../tests/test_asdg_command.md).
