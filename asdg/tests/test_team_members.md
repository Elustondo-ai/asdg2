# Team members tests

These tests check [team_members.py](../skills/asdg-team-members-create/team_members.md), the program that tells a team lead the one next step in creating its twelve role chats.

| Test | What it shows |
| --- | --- |
| `test_one_command_starts_ten_one_at_a_time_then_leaves_two_cards` | From one request the program hands out 01 to 10 in order, says wait once after five, then leaves cards for 11 and 12 and reports 10 of 12 |
| `test_a_denied_start_is_never_retried_and_becomes_the_last_card` | A start the app's permission check denies is handed out once only, and ends as a card after the others |
| `test_two_denials_in_a_row_turn_the_rest_into_cards` | After two denials in a row no further start is tried; every remaining role becomes a card |
| `test_a_refusal_means_wait_while_chats_work_and_cards_once_none_do` | A refusal while this turn's chats still work means wait; a refusal right after a wake-up means the allowance is used, so cards follow |
| `test_typing_the_command_again_starts_only_what_is_missing` | A new run keeps the ten that exist and starts only 11 and 12 |
| `test_a_start_counts_only_when_its_chat_is_in_the_list` | A start the lead reports but the app's list does not show is reported as not seen, and counts once the list shows it |
| `test_an_unreported_start_is_settled_from_the_list_not_repeated_blindly` | A step nobody reported on is repeated only if its chat is absent from the list; a result with no step waiting is refused |
| `test_titles_names_and_arguments_are_fixed_by_the_program` | Titles, short names and call arguments for team 1 and later teams, the fixed prompt, and the card form |
| `test_role_table_matches_focus_choices_and_the_catalogue` | The program's twelve roles equal the short labels in Focus choices and the catalogue's stages; the limits are five and ten |
| `test_command_line_keeps_progress_in_the_ignored_cache_and_prints_one_action` | Each command prints exactly one action, keeps progress in `.asdg/cache/`, which setup's ignore rules cover, and exits 2 on an unknown result or a run that never began |

## Fixtures

A small pretend app inside the test file plays the lead's side: it starts chats until five are working or the allowance is used, and can deny chosen starts or hide chats from the list. No real chat is started.

## Run

```sh
cd asdg && python3 -B -m unittest tests.test_team_members
```

## Limits

The pretend app follows the two limits as the Claude desktop app stated them on 25 November 2026. The real app may change them, and its permission check cannot be predicted. Whether a lead follows the printed steps exactly needs a real session.
