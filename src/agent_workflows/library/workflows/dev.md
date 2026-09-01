---
id: dev
name: Development Workflow
description: Coding, independent QA, and PR review with a human merge decision.
version: 3
---
## Purpose
Deliver a bounded coding request whose acceptance criteria and material contracts are stable, with
independent verification and a local final recommendation.

## Inputs
The identified request, repository instructions, acceptance criteria, non-goals, relevant project
context, current artifact state, and unresolved decisions or risks. The request must be small enough
not to require discovery, preimplementation design/architecture review, or a separate domain,
security, infrastructure, or operational-readiness review.

## Participating agents
- `principal-engineer`
- `qa-engineer`
- `pr-reviewer`

## Flow
1. Confirm the request has stable product and technical contracts and fits this bounded workflow.
   If discovery, UX/architecture reconciliation, threat modeling, infrastructure selection, or a
   separate specialist review is material, stop before implementation and route the work to
   `idea-to-build` or `idea-to-product`; do not extend `dev` with an ad hoc review branch.
2. `principal-engineer` implements the bounded request and hands off the identified artifact,
   criteria status, checks and observations, assumptions, unresolved decisions, residual risks, and
   complete external-action state.
3. `qa-engineer` independently evaluates that artifact and returns PASS or FAIL using
   `assets/quality/qa-report-template.md`.
4. On PASS, `pr-reviewer` evaluates the same artifact, diff, implementation handoff, and QA report,
   then records findings and its local verdict in
   `assets/quality/review-report-template.md`.
5. On APPROVED, provide the complete evidence envelope and local recommendation, then stop for the
   human merge decision.

## Parallel work
No stage is parallel by default because QA and review require the preceding handoff.

## Feedback loops
QA FAIL or PR Review CHANGES_REQUESTED returns the current artifact, finding evidence, affected
criteria, pass conditions, assumptions, decisions, and risks to `principal-engineer`. Each return
consumes one feedback cycle. Refresh affected evidence after a change. After three cycles without
approval, stop and escalate; do not weaken acceptance criteria.

## Human gates
The user decides any product, policy, risk-acceptance, or expanded-scope question, including whether
to continue through a larger workflow. The user decides whether to merge after an APPROVED local
recommendation. The workflow must stop after three feedback cycles for user direction.

## Completion criteria
The request remained within the bounded workflow, all acceptance criteria have current-artifact
evidence, QA returns PASS, PR Review returns APPROVED with no unresolved finding, and the human
receives the complete recommendation envelope. No provider approval or merge occurs in this
workflow.

## Failure and escalation
If materially specialist work is discovered, checks cannot run, evidence is insufficient, a
decision exceeds engineering/reviewer authority, or three feedback cycles are exhausted, report
attempts, current failures, artifacts, and the larger-workflow or human options. Do not claim
completion.
