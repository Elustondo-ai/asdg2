# Planner state machine

Proposed shared lifecycle for the client planner and ASFG2-07. Each uses its own project, artifact paths, and authorized execution commands. The planner evaluates gates, keeps the review page current, and records transitions. The sprint owner decides when to start or close.

```mermaid
flowchart LR
  D[Draft] --> R[Ready] --> A[Active] --> V[In review] --> C[Ready to close] --> F[Closed completed]
  V --> A
  C --> V
  A --> U[Closed unfinished]
  V --> U
  C --> U
```

## States and transitions

| From → To | Event and required evidence |
| --- | --- |
| Draft → Ready | Validate the sprint goal, scoped stories and tasks, acceptance criteria, owners, dependencies, and the documentation checklist. Save the plan and link the required pre-code review artifacts. |
| Ready → Draft | Material scope or prerequisite changes invalidate readiness. Record the reason and the evidence to refresh. |
| Ready → Active | The human approves the exact plan and authorizes start. Verify the sprint start from runtime state. Create the sprint review page with provisional evidence and open checks. |
| Active → In review | Save or refresh the review page and the criterion assessment. Record each criterion as pass, fail, or unverified. Record the reviewed revision and any applicable environment and deployed version. Partial delivery can enter review. |
| In review → Active | The team resumes work or scope changes. Record the change, preserve prior evidence, and refresh affected report entries. |
| In review → Ready to close | Every criterion has current pass evidence. Hosted checks point to the applicable deployed version. Required sprint documents are present and linked. Human acceptance is recorded where the criteria require it. |
| Ready to close → In review | A relevant build, criterion, or required artifact changes or loses verification. Reopen affected checks and preserve unaffected evidence. |
| Ready to close → Closed completed | The human authorizes completed closure. Save the closeout receipt and verify the runtime stop before recording the terminal state. |
| Active, In review, or Ready to close → Closed unfinished | The human authorizes unfinished closure. Save the receipt with outstanding criteria and documents, evidence, and carry-forward owners. Verify runtime stop. |
| Active, In review, or Ready to close → Closed cancelled | If the project supports cancellation, record the human decision and rationale, preserve the receipt, and verify runtime stop. |

## Documentation and gate rules

- Keep one artifact checklist per sprint. Each entry has an owner, due gate, required or optional status, and evidence link. Record missing or stale items with the next action. Skill availability and chat output alone do not establish that a required file exists.
- Maintain one sprint review page from start through closure. It links stories, mockups, tested revisions, deployed versions, acceptance results, and human actions. Define other required specialist documents at planning. At completed closure, link the final receipt from the review page.
- The project status deck and durable project docs are separate deliverables. Track them in the checklist when commissioned, with a named owner and destination. Publication can remain pending after closure unless the approved sprint criteria require it.
- Persist sprint ID, scope revision, state, artifact links, criterion outcomes, and each transition's actor, timestamp, and evidence. On a failed guard, retain the current state and report the missing evidence. Repeated events must not duplicate receipts. On uncertain start or stop, read back runtime state before retrying.
- GitHub status may display the planner's state. Starting, accepting, releasing, and closing each require their own applicable evidence and authorization.

## Acceptance example · LifeBuckets Sprint 006

Given the supplied snapshot, Sprint 006 can enter or remain **In review** once the planner saves the review page. Record release 1 as live and the tested screen fixes as awaiting deployment. Keep AC14 scoped to the release it verified, AC15 pending its remaining hosted checks, AC16–AC18 pending release and hosted review, and AC19 pending the subsequent release and reload check. An attempt to close as completed leaves the sprint in review. An explicit unfinished closure saves those gaps and verifies the stop. The review page comes before the project status deck because it is the sprint's evidence record.
