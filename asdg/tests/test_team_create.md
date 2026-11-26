# Team create tests

These tests check the two skills that start a team in the Claude desktop app: [Team create](../skills/asdg-team-create/SKILL.md), which starts a team's lead chat, and [Team members create](../skills/asdg-team-members-create/SKILL.md), which the lead uses to start its twelve role chats.

| Test | What it shows |
| --- | --- |
| `test_both_skills_are_packaged_registered_and_human_only` | Each skill's page, adapter template and Codex policy are in the package list, the skill is discovered, its Claude adapter cannot be invoked by the model on its own, and the skill index and Help list it |
| `test_each_skill_is_one_short_page_that_asks_nothing` | Each page stays within 50 nonblank lines, says to ask nothing, says it is for the Claude desktop app only, and holds exactly one fixed prompt text |
| `test_team_create_starts_only_the_lead_and_hands_over` | Team create starts exactly one chat; its fixed prompt quotes the human's request word for word, sets 00 Governance and hands over to Team members create; later teams use the existing worktree script |
| `test_role_table_matches_focus_choices_and_the_catalogue` | The twelve role titles in Team members create equal the short labels in Focus choices and the stages in the catalogue, and the fixed role prompt selects the role through Focus and forbids creating chats |
| `test_only_the_human_request_authorizes_and_policy_names_both_routes` | Team members create names its two authorizations and skips existing roles, and the session policy and runtime contract permit chat creation through these skills |

## Fixtures

None. The tests read the product's own pages, templates, package list and catalogue.

## Run

```sh
cd asdg && python3 -B -m unittest tests.test_team_create
```

## Limits

The tests check wording and packaging only. Whether the app starts the lead, lists the role chats under it, and lets the lead start twelve chats on its first turn needs a real session in the Claude desktop app.
