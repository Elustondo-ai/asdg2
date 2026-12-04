# Give 07 Planning ownership of Scrum advice, checks and GitHub visibility

**Status** Proposed ASFG framework story. **Priority** Important to Pablo. Sprint and sequence are open.

As a team member, I want the Planner to show where our sprint stands, explain what deserves attention and enforce the agreed rules when work changes state. I want to open GitHub and see the whole product backlog, the current sprint and the evidence behind each item.

## What prompted the story

In LifeBuckets 001, sprint state records an objective, paths and acceptance criteria. The implementation guard checks whether the sprint is active and the file is in scope. A permitted path alone cannot tell the team which story the change advances. The direct start command can skip the skill’s clean-branch preflight. Direct stop clears the active state without the closeout that the skill records. [Sprint gate](https://github.com/Elustondo-ai/lifebuckets/blob/72d8bfce2e6339858e1cbcee097a7553ff581f3e/asfg/00-governance/docs/sprint-gate.md) · [Sprint state](https://github.com/Elustondo-ai/lifebuckets/blob/72d8bfce2e6339858e1cbcee097a7553ff581f3e/asfg/00-governance/docs/sprint-state.md)

07 already owns on-demand Project Plan Sync. In 001 it synchronizes Issues and selected Project fields, including a text sprint identifier. Build on its stable issue identities, conflict detection and recovery. [Existing sync procedure](https://github.com/Elustondo-ai/lifebuckets/blob/72d8bfce2e6339858e1cbcee097a7553ff581f3e/asfg/07-planning/skills/project-plan-sync/SKILL.md)

## Acceptance criteria

1. **Own the workflow.** 07 owns Scrum guidance and the procedures for sprint alignment, start, review and close. Existing commands route to the same procedures. Preserve specialist ownership of evidence and human decisions to start, cancel or close a sprint. Use the [Planner state machine](planner-state-machine.md) for the proposed transitions.
2. **Define the Scrum standard.** Map team accountabilities, events, artifacts and commitments to the [official Scrum Guide](https://scrumguides.org/scrum-guide.html). Cover the Product Goal, Sprint Goal and Definition of Done. Identify what software can check, what the team must inspect, and which additional checks are ASFG policy. A formal certification claim requires a named scheme, assessor, scope and assessment evidence. Selecting these remains open.
3. **Give actionable advice.** For a real or fixture sprint, status shows the goal, phase, selected work, blockers and missing evidence. For each recommendation, identify the affected issue, the evidence, a concrete next action and who can act. Demonstrate a blocked dependency, work unrelated to the goal, and an item that fails the Definition of Done. Make clear which findings prevent a transition and which call for team judgment.
4. **Close the known loopholes.** Apply the same transition checks through skills, CLI and supported hooks or integrations. Test a start that skips readiness or branch preflight, a write in an allowed path without an authorized work item, and a completed close with missing evidence. On refusal, retain the prior state and explain the remedy. A human can close unfinished work with its gaps and carry-forward items recorded. A repeated close yields one receipt.
5. **Make the plan visible in GitHub.** Give the team direct links to the GitHub Project and its Issues. Provide an ordered product backlog, a current sprint view and a view of blocked or unfinished work. Show epic, story and task relationships, iteration, goal, owners, dependencies, status and links to acceptance evidence. Starting from the board alone, a reviewer can find every planned item, see why an item is blocked and trace completed work to evidence.
6. **Verify the board against the plan.** Reconcile the board and Issues with the Planner’s authorized state. Test an external change to Done with missing evidence, concurrent edits, an interrupted sync and a retry. Keep conflicts visible and preserve human decisions. Verify no missing or duplicate items through a GitHub readback and a clean second preview. Report the last successful sync when GitHub is unavailable.

## Evidence for the first walkthrough

Replay LifeBuckets Sprint 006 using the [existing acceptance example](planner-state-machine.md#acceptance-example--lifebuckets-sprint-006). Have the Planner explain why the pending hosted checks prevent completed closure, identify the next action, and show the corresponding Issues in a test Project. Keep the formal review of Scrum alignment and the results of the software checks available separately. [Review discussion](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.ahzbkrbppa1x)
