# How much does every ASFG specialist need to know?

**Status** Proposed for discussion. **Priority** Unassigned.

As a specialist, I want to know which rules apply to my work, who owns the decisions I depend on, and where to find more detail when I need it.

Pablo raised the risk of a “God object,” especially when it is a superclass. A procedure added to a superclass reaches every subclass. ASFG has a similar design question because every specialist reads the shared runtime contract. As role-specific exceptions accumulate there, a change for one specialist can give every other specialist more to read and interpret.

## Questions to resolve

- Which rules must every role apply directly? Readable documentation is one example. Which topics need only a shared vocabulary and a named owner for questions or handoffs?
- How much planning knowledge does 00 Governance need to route a request? How much does 02 Purpose need to supply and review a story’s purpose? Which backlog and synchronization procedures belong with 07 Planning?
- When should a specialist consult another role’s guidance, and how will they find the authoritative rule when they need it?

## Proposal for Scrum skills

The [Planner Scrum enforcement story](planner-scrum-enforcement.md) takes this proposal into delivery. It covers actionable advice, consistent checks across commands, and the product and sprint backlogs in GitHub Projects and Issues.

Pablo proposes that 07 Planning own Scrum procedures. In LifeBuckets 001, 07 already owns plan preparation and Project Plan Sync. Review the four shared skills Sprint Align, Start, Review and Close for transfer to 07. Trace one sprint from alignment to closeout to identify where Planning calls on a specialist for evidence, where the human decides, and where the shared sprint gate checks permission to edit. The stage layout remains a reference for finding every role’s documents. [Review discussion and screenshot](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.ahzbkrbppa1x)

## Acceptance criteria for the discussion

1. Trace the instructions that 00 Governance, 02 Purpose and 07 Planning consult for one proposed change to a story. Identify the decision each makes and the detail each needs.
2. Compare that example with the readability rule. Propose a criterion for putting a rule in the shared contract, in a specialist’s instructions, or behind a reference consulted for a particular task.
3. Test the proposal against one change to 07’s backlog synchronization procedure. Identify which other roles would need to know about the change and why. Record the decision and any remaining questions before proposing edits to the framework.

The discussion can begin with the current contracts and the LifeBuckets review. [Planning knowledge by role](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.jsceupgxoxf4) · [Runtime contract and authority](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.xgicyb2wvqef)
