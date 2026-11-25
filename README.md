# ASDG workshop

This repository is where the ASDG methodology is maintained. The methodology itself is the [`asdg/`](asdg/README.md) folder, laid out exactly as a client project receives it.

| You want to | Go to |
| --- | --- |
| Understand or use ASDG in a project | [The product's own README](asdg/README.md) |
| Change ASDG | [The workshop instructions](AGENTS.md), then the files under `asdg/` |
| Check that the product is consistent | `python3 asdg/scripts/check.py --integrity` |
| Run the tests | `python3 -B -m unittest discover -s asdg/tests` |

This repository is a meta project. ASDG is not installed here and must not be: to try the methodology in a real session, install it into a separate, nearly empty client repository.
