# Tests for the asdg command and its installer

[Source: test_asdg_command.py](test_asdg_command.py) exercises [the installer](../tools/install_command.md) and [the command](../tools/asdg_command.md) as a first-time developer would. It uses a fresh home folder and a PATH without `~/.local/bin`.
Once per run it stages a workshop: a committed copy of this worktree as it is now, with the canonical origin, standing in for a fresh clone. No network is used.

| Case | What is asserted |
| --- | --- |
| Install | The launcher is executable and the configuration names the staged checkout. The PATH line is printed; the startup file is edited only with `--yes`, and only once. `asdg --version` works from outside the workshop |
| The README flow | Two projects without a Git remote. `init` in one asks for the client, shows the plan, installs Claude Code files only, verifies and names `/asdg-status`. The other stays byte-for-byte unchanged and `asdg status` there is refused. A second `init` points to `update`; the first `update` adds ASDG's records and the second is already up to date |
| Declining | Answering no leaves the project unchanged |
| No suitable Python | With no `python3`, and with one that fails the version check, `install.sh` stops with the platform's instructions and installs nothing |
| Refusals | `init` in the workshop, `update` without ASDG, and `init` outside any Git project |

Run `python3 -B -m unittest discover -s asdg2/tests -p test_asdg_command.py` from the repository root; it takes about ten seconds.
These tests show the files and messages a developer gets. They do not start Claude Code or Codex in the new project.
