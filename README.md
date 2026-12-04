# ASDG workshop

This repository is where the ASDG methodology is maintained. The methodology itself is the [`asdg/`](asdg/README.md) folder, laid out exactly as a client project receives it.

## Quick Start

### Install ASDG2 in your Computer

```bash
# Install ASDG in your computer
git clone https://github.com/Elustondo-ai/asdg2.git
cd asdg2
./install.sh
asdg --version
```

### Initialize ASDG in your Project

```bash
# From any existing project the developer chooses
cd ~/projects/my-app
asdg init
# Later, from that same project
asdg update
```

## Notes:

- **`./install.sh`** needs Git and Python 3.9 or newer; `asdg update` in a Codex project needs 3.11 or newer. It puts the `asdg` command in `~/.local/bin` and records this checkout in `~/.config/asdg/config.json`. If `~/.local/bin` is not on your PATH, it offers to add it and prints the line to run in the current terminal. Nothing is built: `asdg init` installs straight from this checkout.
- **`asdg init`** adopts ASDG in the current Git project only. It asks whether you use Claude Code, Codex or both, shows the files it will add, applies them when you say yes, verifies the result and tells you how to start your first ASDG session.
- **`asdg update`** brings that project up to date with this checkout as it is now; run `git pull` here first for a newer ASDG. It keeps your own edits whose upstream is unchanged, and stops without changing anything on a conflict.
- **Inside an ASDG project,** other commands run that project's own copy, for example `asdg status` and `asdg verify`.

Other ways to install, such as from a ZIP, are in [the product's installation guide](asdg/docs/installation.md).

## Working on ASDG itself

| You want to | Go to |
| --- | --- |
| Understand or use ASDG in a project | [The product's own README](asdg/README.md) |
| Change ASDG | [The workshop instructions](AGENTS.md), then the files under `asdg/` |
| Check that the product is consistent | `python3 asdg/scripts/check.py --integrity` |
| Run the tests | `python3 -B -m unittest discover -s asdg/tests` |
| Use this repository's own skills and tools | [The `asdg2/` folder](asdg2/README.md): skills named `asdg2-` for checking, recording, building, trying in a sample project, updating a client and publishing, and the `asdg` command |

This repository develops ASDG. ASDG is not installed here and must not be; `asdg init` and `asdg update` refuse this folder.
