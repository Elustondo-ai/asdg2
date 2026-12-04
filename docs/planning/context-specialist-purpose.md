# Give 01 Context a clear job and a worked example

**Status** Proposed ASFG framework story. **Priority** Unassigned.

As someone starting a project, I want 01 Context to explain who is involved, what their words mean, which constraints shape their work, and what still needs to be checked. I should be able to hand that brief to 02 Purpose and see which decisions it informs.

## Review finding

Pablo found the role entry cluttered and the existing Analyze Context procedure much clearer. In LifeBuckets 001, 22 of the 28 nonblank lines outside Markdown headings in 01’s AGENTS.md also appear verbatim in another numbered role entry. The output contract asks for a “context package” without showing one. The skill already explains how to investigate a domain and handle conflicting accounts. [Review and screenshots](https://docs.google.com/document/d/1TRIhwoW1Fnt-RrfS1irGsncmpBSDtiCHNbGmAViLBCs/edit#heading=h.t5r6ekujyou1)

## Acceptance criteria

1. Open the README and role entry with the question 01 answers, the evidence it takes in, what it produces and who will use it. Give a short example of a handoff to 02 Purpose. Point to shared ownership and runtime rules and keep the role’s own decisions and boundaries easy to find.
2. Keep the four-step method in the existing skill. Gather stakeholder statements, terms and constraints. Distinguish observations, attributed claims, assumptions and open questions. Show conflicting interpretations and their sources. Deliver a concise context brief with questions for review. Link to the method from the role entry.
3. Show a worked LifeBuckets example. The glossary connects the screen label “Condition” to the documents’ “Status” and the code field `status`. Trace the different terms to their sources, explain their relationship, and show how a downstream reader can use the result. [LifeBuckets glossary](https://github.com/Elustondo-ai/lifebuckets/blob/72d8bfce2e6339858e1cbcee097a7553ff581f3e/docs/asfg/01-context-and-domain-analysis/05-glossary.md)
4. Exercise the role with two conflicting sources and an unanswered stakeholder question. A reviewer can trace each material claim, identify what remains uncertain, and name the question to take to the stakeholder. Keep the host-specific “Ask Codex” role interview in the acceptance tests.

Use the existing shared rules for links while the [ASFG Common exploration](asfg-common-and-governance.md) is pending. This story can proceed independently of that design decision.
