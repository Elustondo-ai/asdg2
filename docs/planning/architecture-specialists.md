# Next story · Create the architecture specialists

**Backlog priority:** Next story. **Status:** Proposed. **Scope:** ASFG methodology.

As a team lead, I want ASFG architecture work to have named specialists with clear responsibilities and handoffs, so the team can surface risks early, including risks already present in the target branch.

## Acceptance criteria

1. Inventory the architecture responsibilities across Stage 05 and Stage 08. Publish the complete specialist roster with each role's remit, inputs, deliverables, activation points, and overlap or escalation rules. Implement and register every role in that roster using existing ASFG conventions. Verify that the team lead can invoke each specialist and receive an evidence-backed contribution.
2. Give Security explicit responsibility for reviewing known dependency vulnerabilities at architecture review and release readiness. Check the target branch baseline using GitHub Dependabot or another approved source, then check the proposed change. Report findings already present on the baseline and findings introduced by the change. Record the branch and revision, evidence source, severity, triage owner, and next action. Report inaccessible or stale evidence as unverified.
3. Have the team lead surface material findings in the team review and route them for triage even when they fall outside the current diff. Use the existing release criteria to determine whether a finding blocks release.
4. Verify with a simulated GitHub push result based on LifeBuckets. GitHub reported 59 known dependency security issues on `main` after accepting a push, and the issues were reported as pre-existing. The review must surface the baseline issues before push when the evidence is available, preserve their attribution to `main`, and record follow-up even if the proposed change introduced zero alerts. Also verify reporting when advisory data is unavailable.

This story creates specialist roles and their review workflow. Triage and remediation of individual LifeBuckets alerts belong in follow-up work owned by that project.
