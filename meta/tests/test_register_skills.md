# Tests for skill registration

[Source: test_register_skills.py](test_register_skills.py) exercises [register_skills.py](../tools/register_skills.md) in a temporary folder, and then checks this repository itself.

| Case | What is asserted |
| --- | --- |
| One open skill and one asked-only skill | Each gets an adapter for both tools; only the asked-only one gets the Claude flag and the Codex policy; every adapter links back to its source |
| Missing, hand-edited and leftover adapters | Each is reported as a problem |
| A skill without the `asdg-meta-` prefix | Refused |
| This repository | Registration is current, every skill is within 50 nonblank lines, and no path in the product's package list belongs to ASDG Meta |

Run `python3 -B -m unittest discover -s meta/tests -p test_register_skills.py` from the repository root.
These tests show the files are right. They cannot show that Claude Code or Codex lists the skills in a new session.
