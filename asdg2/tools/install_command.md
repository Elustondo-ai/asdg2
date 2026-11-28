# Install the asdg command

[Source: install.sh](../../install.sh) at the repository root, and [install_command.py](install_command.py), which it runs. A developer runs `./install.sh` once per machine, from their clone of asdg2.

| Step | Where | What happens |
| --- | --- | --- |
| Find Git | `install.sh` | Missing Git stops with install instructions for macOS or Linux |
| Find Python | `install.sh` | The first `python3`, `python3.13` … `python3.9` at 3.11 or newer, otherwise the first at 3.9 or newer. None stops with instructions for the platform |
| Check the checkout | `install_command.py` | It must be a Git clone, and its package must match its manifest, as `asdg init` will require. Below 3.11 without `tomli`, a note says Codex updates need 3.11 |
| Install | `install_command.py` | Writes `asdg`, a two-line launcher naming that Python and [the command](asdg_command.md), into `~/.local/bin` (or `~/bin` when that is already on the PATH, or `--bin-dir`) |
| Record | `install_command.py` | Writes `~/.config/asdg/config.json` (or under `XDG_CONFIG_HOME`) with this checkout's path and the Python used |
| PATH | `install_command.py` | When the folder is not on the PATH, it asks before adding one `export` line to the shell's startup file (`--yes` agrees without asking). It never adds the line twice, and always prints it for the current terminal |

## Interface

`./install.sh [--bin-dir DIR] [--yes]`; `install_command.main(argv, env)` takes the same options plus `--python`. Running it again rewrites the launcher and the configuration, which is how a moved checkout is re-recorded.

## Effects and failures

Only files in the developer's home folder are written. Nothing is built or downloaded, and no project is touched. ASDG itself is never installed into this repository.
Exit status is 1 when Git or a suitable Python is missing, or the checkout is not a verified clone. The line it prints still has to be run in the current terminal, because no installer can change its parent shell's PATH.
Tests are in [the test companion](../tests/test_asdg_command.md).
