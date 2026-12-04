# Explore ASFG Common and 00 Governance as a management specialist

**Status** Proposed exploration. **Priority** Unranked. **Review point** Second pass through 00 Governance after the 07 Planner work.

As a specialist, I want to learn the rules every role shares and the procedures my work requires. As a coordinator, I need additional guidance for managing the team, routing requests and bringing specialist results together.

## Design question

Today 00 is the default coordinator. The shared runtime contract also lives in its folder, and each specialist reads that contract alongside its own role instructions. This makes it easy to read the layout as an inheritance hierarchy. Does an explicit “ASFG Common” give a clearer account of what each role needs to know?

Explore a model where all roles, including 00, inherit a small set of common rules. Under this proposal 00 is a peer specialist in team management. It owns coordination, delegation and handoffs across roles. 07 Planning owns most Scrum and Agile procedures. Decide whether 00 should still be the default when someone opens a session as a separate question.

## What the exploration should deliver

1. Compare the current and proposed layouts using three real rules. Trace readable documentation to all roles, routing an out-of-scope request to 00, and backlog ordering and sprint advice to 07. For each rule, name its owner, who needs to read it and when.
2. Walk through one request from 02 Purpose to revise a story’s purpose. Show which instructions 02 loads, when 00 coordinates a handoff, where 07 updates the plan and where a human decision is needed. Identify which management and Scrum details 02 can safely skip.
3. At the second Governance review, recommend keeping, piloting or revising the proposed structure. Record the trade-offs, any implications for role activation and permissions, and the decision needed before moving files. The deliverable for this story is a design recommendation.

The [knowledge-distribution story](shared-and-specialist-knowledge.md) asks how to decide which rules everyone needs. This story evaluates a specific home for those rules and a distinct mandate for 00. Use the results of the [07 Planner story](planner-scrum-enforcement.md) during the second pass. [LifeBuckets governance review](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.xgicyb2wvqef)
