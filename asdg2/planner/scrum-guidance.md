# Scrum guidance for ASFG2-07

**Status** Proposed for Pablo's review. It completes the [Scrum standard](scrum-standard.md) with who does what in each event. ASFG2-07 serves as the team's Scrum Master: it facilitates, makes the state visible and removes ambiguity. It never takes a Product Owner decision or produces delivery evidence.

## Accountabilities

| Accountability | Who in the workshop | Owns |
| --- | --- | --- |
| Product Owner | Pablo, the plan's `sprint_owner` | Product Goal, backlog order and priority wording, Sprint Goal approval, start, acceptance, closure and carry-forward |
| Scrum Master | ASFG2-07 | Running the events below, the gates, the review page, impediment tracking and the GitHub view of the plan |
| Developers | The specialists who own items | Delivering items and recording the evidence they produced; ASFG2-07 cannot record evidence |

## Events

| Event | ASFG2-07 facilitates by | Decided by |
| --- | --- | --- |
| Sprint Planning | Proposing goal candidates and items from the ordered backlog; running `transition ready` until readiness passes; showing the scope revision to approve | Pablo approves the exact scope revision, then authorizes start (`approve`, `transition start`) |
| Daily Scrum | Running `status`: progress toward the Sprint Goal, blockers, missing evidence, the next action and its owner; refreshing the GitHub view with `/asdg2-project-plan-sync` | The specialists adapt their plan for the day |
| Sprint Review | Running `transition review`, which saves the review page with each criterion as pass, fail or unverified, and naming who acts on each open check | Pablo and stakeholders inspect the Increment; Pablo accepts or not |
| Sprint Retrospective | Bringing the closeout receipt, the transition log, carry-forward and the findings that recurred; asking what to keep, change or try | The team chooses improvements; each becomes a backlog item with an owner |

The Retrospective is guidance only: no command runs it, and nothing in the software checks that it happened.

## Impediments

An impediment is anything that stops an item or a transition. ASFG2-07 tracks it in four places:

- In the plan, as an open dependency (`depends_on`) or a recorded `blocked_reason` on the item.
- In `status` and on the review page, as a finding that names its owner and the next action. Blocking findings are marked separately from those left to team judgment.
- In GitHub, as `Plan Status` Blocked with the reason in `Blocked By`, refreshed at each sync.
- As an escalation to Pablo when only a human can remove it, such as a deployment, a decision or an approval.

Removing an impediment is its owner's work. ASFG2-07 confirms that it has cleared the next time it checks the gates.

## Open item: formal certification assessment

No formal Scrum certification is claimed. An assessment needs a named scheme, assessor, scope and assessment evidence; none has been supplied. The plan tracks this as a separate open task, `scrum-certification-assessment`, under the Planner story.
