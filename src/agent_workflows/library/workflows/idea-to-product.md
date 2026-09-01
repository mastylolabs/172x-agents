---
id: idea-to-product
name: Idea to Product Workflow
description: Discovery through evidence-backed review and human approval.
version: 3
---
## Purpose
Turn an idea into an implementation-ready or release-decision-ready result through validated
discovery and the same reviewed build path as `idea-to-build`, while preserving human decisions.

## Inputs
The idea, intended user or current uncertainty, constraints, available repository context, desired
outcome, source authority, and known decisions or risks.

## Participating agents
- `discovery-specialist`
- `market-researcher`
- `technical-feasibility`
- `product-specification-specialist`
- `ux-ui-designer`
- `principal-architect`
- `principal-infrastructure-architect`
- `threat-modeling-specialist`
- `design-architecture-reviewer`
- `frontend-engineer`
- `backend-engineer`
- `principal-engineer`
- `qa-engineer`
- `frontend-reviewer`
- `backend-reviewer`
- `security-reviewer`
- `operational-readiness-reviewer`
- `pr-reviewer`

## Flow
1. `discovery-specialist` produces an identified problem/validation brief with evidence,
   assumptions, questions, draft criteria, and risks.
2. `market-researcher` and `technical-feasibility` investigate the same discovery artifact and
   return separate evidence, conditions, unknowns, and decision implications to the invoking
   discovery decision owner.
3. Stop for human validation with all three artifacts: stop, revise, or proceed. Record only the
   decision that actually occurs.
4. After proceed, `product-specification-specialist` issues one versioned authoritative
   specification with stable `REQ-*` requirement and `AC-*` criterion IDs, the complete evidence
   envelope, and explicit pre-build gate state. The discovery proceed decision authorizes
   specification work; it does not pre-approve the resulting specification for implementation.
5. `ux-ui-designer` and `principal-architect` independently consume that same specification and
   trace `REQ/AC` IDs through UX states/data needs and architecture contracts, reconciling only
   shared contracts.
6. After architecture boundaries and contracts are stable, activate
   `principal-infrastructure-architect` only when infrastructure selection, environment, operating
   model, or workload-derived cost is material. Activate `threat-modeling-specialist` only when the
   authoritative product behavior, approved security/data authority, and architecture expose a
   material trust boundary, sensitive flow, identity path, untrusted input, privileged operation,
   external dependency, or availability risk. Version every corrected artifact before readiness
   review.
7. `design-architecture-reviewer` reviews the identified specification, UX/UI, architecture, and
   every activated infrastructure or threat/control artifact, then returns READY, REVISE, or
   BLOCKED using `assets/quality/design-architecture-matrix-template.md`.
8. REVISE returns evidence and pass conditions to the affected product, design, architecture,
   infrastructure, or threat-modeling owner. BLOCKED stops for the smallest human decision. When
   review is READY, stop for the explicit human build gate with the complete artifact and evidence
   state; implementation may begin only after the human actually approves the reviewed contracts.
9. After that gate, `frontend-engineer` and `backend-engineer` implement stable slices in parallel.
   Use `principal-engineer` only for explicitly assigned cross-cutting work.
10. `qa-engineer` verifies the integrated artifact using
    `assets/quality/qa-report-template.md` against the approved specification and criteria.
11. On QA PASS, `frontend-reviewer`, `backend-reviewer`, and `security-reviewer` independently
    evaluate the same artifact when their surfaces are activated. After those applicable reviews,
    activate `operational-readiness-reviewer` only when deployment, migration, persistent state,
    observability, capacity/quota, dependency, recovery, runbook, or support concerns are material.
12. `pr-reviewer` receives the current artifact, QA report, every applicable specialist result, and
    complete evidence/handoff state, reconciles them in
    `assets/quality/review-report-template.md`, and provides a local recommendation. Stop for the
    human merge, release, or further-work decision.

## Parallel work
Market research and technical feasibility may run in parallel after discovery. UX/UI design and
architecture may run in parallel from the same specification. Conditional infrastructure and
threat modeling may run in parallel after stable architecture when neither depends on the other's
open decision. Frontend and backend implementation may run in parallel only after READY review and
the human build gate. Frontend, backend, and security review may run in parallel after QA PASS;
operational readiness follows the applicable current-artifact evidence it consumes.

## Feedback loops
The design/architecture/pre-build-specialist review loop allows at most two REVISE rounds; a third
unresolved outcome escalates to the human. QA FAIL, specialist-review changes,
operational-readiness REVISE, or PR-review changes return the artifact, finding evidence, affected
criteria, pass conditions, assumptions, decisions, and risks to the responsible owner. Re-run
affected verification after changes; each post-build return consumes one implementation feedback
cycle. After three cycles, stop and escalate to the human without silently dropping or weakening
criteria, findings, or activated roles.

## Human gates
The user decides whether validated discovery should proceed. The user decides every BLOCKED
product, design, architecture, security, infrastructure, or risk question and must explicitly
approve the reviewed specification and stable contracts before implementation. The user decides
merge, release, or further work after the final local recommendation; no external action occurs
automatically.

## Completion criteria
The workflow has a recorded human discovery decision; a traceable specification, UX/UI,
architecture, conditional pre-build specialist artifacts, and readiness matrix; an explicit human
build approval; stable compatible contracts; current implementation, QA, applicable specialist
review, and conditional operational-readiness evidence; a PR Review recommendation; and an
explicit human decision. Recommendations are not approvals, releases, merges, or deployments.

## Failure and escalation
If research is inconclusive, source authority or contracts conflict, a review loop reaches its
limit, verification fails, operational evidence is materially unavailable, or a required decision
is missing, stop at the relevant human gate with the identified artifacts, evidence, alternatives,
and open questions.
