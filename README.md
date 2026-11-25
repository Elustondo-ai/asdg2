# ASDG workshop

This repository is where the ASDG methodology is maintained. The methodology itself is the [`asdg/`](asdg/README.md) folder, laid out exactly as a client project receives it.

| You want to | Go to |
| --- | --- |
| Understand or use ASDG in a project | [The product's own README](asdg/README.md) |
| Change ASDG | [The workshop instructions](AGENTS.md), then the files under `asdg/` |
| Check that the product is consistent | `python3 asdg/scripts/check.py --integrity` |
| Run the tests | `python3 -B -m unittest discover -s asdg/tests` |
| Use this repository's own skills | [The `asdg2/` folder](asdg2/README.md): six skills named `asdg2-`, for checking, recording, building, trying in a sample project, updating a client and publishing |

This repository develops ASDG. ASDG is not installed here and must not be.

## Trying it in a sample project

To see ASDG work in a real session, build a package here and install it into a separate, nearly empty Git repository. These steps were run on 25 November 2026 with a one-file sample project and the Claude integration.

1. In this repository, build the package. It prints the path of a ZIP file:

   ```bash
   python3 asdg/scripts/build_distribution.py --output /tmp/asdg-package
   ```

2. In the sample project, unzip it. This creates the project's own `asdg/` folder:

   ```bash
   unzip /tmp/asdg-package/asdg-*.zip -d .
   ```

3. Still in the sample project, preview the installation. Use `codex` or `both` instead of `claude` as needed, and read the plan it prints:

   ```bash
   python3 asdg/scripts/init.py --client claude --dry-run
   ```

4. Apply that exact plan with the token from the preview, then check the result:

   ```bash
   python3 asdg/scripts/init.py --client claude --apply --plan TOKEN
   ```

   ```bash
   python3 asdg/scripts/cli.py verify
   ```

After that, open the sample project in a new agent session: the `asdg-*` commands and the roles are installed there, not here.
