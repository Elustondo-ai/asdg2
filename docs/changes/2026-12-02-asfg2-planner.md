# ASFG2 workshop planner

Pablo requested a workshop planner modeled on the client Planning specialist, with a distinct identity and scope. The workshop agent is ASFG2-07. It assembles the workshop backlog, preserves source wording and decisions, and proposes priorities, dependencies and sprint scope. It can create or revise workshop stories when asked.

The [agent contract](../../asdg2/agents/asfg2-planner.md) governs the Codex and Claude registrations and the [planner skill](../../asdg2/skills/asdg2-planner/SKILL.md). Workshop stories live under `docs/planning/`. The distributed client role remains ASDG-07. The product manifest covers `asdg/`, and the workshop-only files are outside that tree.

Product integrity and the four registration tests passed. Static checks verified the planner identity and contract links. The workshop suite ran 12 tests with one installer error because the test expects `.bashrc` and the installer uses `.bash_profile` on macOS. Native agent invocation has not been exercised.

The product suite passed under Python 3.13 with 426 tests run and 15 skipped. The default Python 3.9 run had 34 failures and one error, including TOML-dependent cases. The 15 skips match across both local runs. The previous workshop record reported eight skips in a different environment.
