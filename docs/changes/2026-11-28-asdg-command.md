# Install asdg once, then adopt ASDG project by project

Pablo passed on ChatGPT's request for a first-time developer experience. Clone asdg2, run `./install.sh` once, then run `asdg init` in each project the developer chooses and `asdg update` there later. The existing engines were to be reused with the smallest changes, and the result proven by following only the README in a fresh shell with two disposable projects.

## What already worked, and what was missing

- **Installing from a clone already worked.** `init.py --source --commit` installs straight from a verified checkout at an exact commit, so nothing needs building or downloading. `update`, committed as `3e04755`, already updates from the workshop.
- **Missing pieces:** a command on the PATH, a remembered workshop path, a client choice, a readable plan with a confirmation, and first-session guidance.
- **`update` refused a project without a Git remote,** with `Target needs an identifiable origin repository`. Most disposable and brand-new projects have none.

## What changed

- **`install.sh`** at the root finds Git and Python 3.9 or newer, preferring 3.11 or newer. Otherwise it prints install instructions for macOS or Linux. It then runs [`install_command.py`](../../asdg2/tools/install_command.md).
- **`install_command.py`** checks the clone's integrity and writes the `asdg` launcher to `~/.local/bin`. It records the checkout in `~/.config/asdg/config.json`, and offers to add that folder to the PATH.
- **[`asdg_command.py`](../../asdg2/tools/asdg_command.md)** is the command. `init` asks for the client, summarizes the engine's preview, applies after a yes, verifies and prints how to start the first session. `update` summarizes, applies and verifies, and stops on any conflict. Other commands run the project's own CLI. It writes no project file itself.
- **In the product,** `repository_identity` names a client without any remote `local/<project ID>`. That covers `update` and `push-replace` targets and `verify`; `promote` and `upgrade` still require an origin. The new test failed first with the error above.
- **Docs.** The root README has the requested Quick Start. The `asdg2` README, this repository's `AGENTS.md` table, the companions and five workshop tests were added or updated.

## What was checked

| Check | Result |
| --- | --- |
| README trial in a fresh shell (setup below) | Every step succeeded. `asdg --version` works outside the workshop, `init` touched only `my-app`, `verify` passes, `other-app` is unchanged, the first `update` added ASDG's records and the second was already up to date |
| Workshop suite | 12 run, none failed (5 new) |
| Product suite | 425 run, none failed, 8 skipped (one new) |
| Integrity after recording | Pass; receipts appended, manifest refreshed |

**Trial setup, not typed by the developer.** The change is not on GitHub's default branch. So the README's GitHub URL was served from a local mirror of this worktree's staged commit, through Git's own `url.insteadOf` and an ssh stand-in. The clone's origin therefore reads as GitHub, exactly as a real clone's does. The shell started with an empty environment and a home folder holding two committed projects without remotes.

## Not done or not verified

- No real clone from GitHub; macOS and its installer branches were not tried.
- Claude Code and Codex were not started in the new project, so the first-session instructions are untested in a live agent.
- A project that later adds a remote gets a new identity; its records then name another repository and `update` refuses until reconciled.
- `asdg init` does not add a second client to a project that already uses ASDG. A workshop-wide list of client projects was deferred, as asked.
- Committed as `a53349e` on the review branch `claude/bold-planck-tz14vw` only; it is not merged.
