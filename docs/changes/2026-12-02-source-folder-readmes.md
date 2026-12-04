# Source folder READMEs

During the LifeBuckets review, Pablo could follow a file’s code companion but still had to ask what the containing folder meant. He asked for that explanation to become part of the framework.

The [folder README standard](../../asdg/00-governance/docs/code-companions.md#folder-readmes) applies to maintained source directories, including grouping folders. Authors explain the folder’s responsibility and link to a useful starting point. Grouping folders link to their child guides. The documentation workflow covers the source tree at baseline and affected guides during later changes. Reviewers check the description and follow the links.

Package integrity passed. The product suite ran 426 tests with 15 skipped, matching the preceding local run. The workshop suite passed 11 of 12 tests. The installer test expects a bashrc file on macOS, where the installer selects bash_profile. The same test failed on the unmodified baseline.

## Open field check

- [ ] On the next project change that adds or renames a maintained source folder, inspect the diff for its README and the updated parent link. Follow the links and compare the explanation with the files. Record the project, commit or change link, README path, and result here before closing the check.

A fresh Claude client initialized from the revised package received the bootstrap, authoring guidance, and review criteria. The LifeBuckets app guides are the worked example.
