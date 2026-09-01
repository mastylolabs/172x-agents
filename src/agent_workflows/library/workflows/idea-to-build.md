---
id: idea-to-build
name: Idea to Build Workflow
description: Turns a documented vision into reviewed UX and architecture, implementation, QA, and a human decision.
version: 3
---
## Purpose
Build a product from an idea, vision, and named source materials without allowing product intent,
UX/UI, security controls, infrastructure assumptions, backend architecture, or implementation to
drift from one another.

## Inputs
The idea, vision, explicitly named documentation or repository paths, desired outcome, constraints,
current product/technical context, source authority, and known decisions or risks.

## Participating agents
- `brief-author`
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
1. `brief-author` accounts for every supplied source and produces one versioned authoritative brief
   with stable `BR-*` constraints/outcomes, `AC-*` criteria, evidence state, assumptions,
   unresolved decisions, residual risks, and explicit pre-build gate state.
2. `ux-ui-designer` and `principal-architect` work independently from that same identified brief
   and trace its `BR/AC` IDs through UX states/data needs and architecture contracts. Neither role
   treats the brief as human build approval.
3. After architecture boundaries and contracts are stable, activate
   `principal-infrastructure-architect` only when infrastructure selection, environment, operating
   model, or workload-derived cost is material. Activate `threat-modeling-specialist` only when the
   approved security/data authority and proposed architecture expose a material trust boundary,
   sensitive flow, identity path, untrusted input, privileged operation, external dependency, or
   availability risk. Return any correctable gap to its owning artifact and version every revision.
4. `design-architecture-reviewer` reviews the identified brief, UX/UI, architecture, and every
   activated infrastructure or threat/control artifact, then returns READY, REVISE, or BLOCKED in
   `assets/quality/design-architecture-matrix-template.md`.
5. REVISE returns finding evidence and pass conditions to the affected `brief-author`,
   `ux-ui-designer`, `principal-architect`, `principal-infrastructure-architect`, or
   `threat-modeling-specialist`; revised artifacts receive new identities before review. BLOCKED
   stops for the smallest human decision.
6. When review is READY, stop for the explicit human build gate with all source artifacts, matrix,
   criteria/evidence status, assumptions, decisions, residual risks, and actual external-action
   state. Implementation may begin only after the human actually approves the reviewed contracts.
7. After that gate, `frontend-engineer` and `backend-engineer` implement their stable slices in
   parallel. Use `principal-engineer` only for explicitly assigned cross-cutting work.
8. `qa-engineer` verifies the integrated artifact and returns
   `assets/quality/qa-report-template.md` against the brief and criteria.
9. On QA PASS, `frontend-reviewer`, `backend-reviewer`, and `security-reviewer` independently review
   the same QA-backed artifact when their surfaces are activated. After those applicable reviews,
   activate `operational-readiness-reviewer` only when deployment, migration, persistent state,
   observability, capacity/quota, dependency, recovery, runbook, or support concerns are material.
10. `pr-reviewer` receives the current artifact, QA report, every applicable specialist result, and
    complete evidence/handoff state, reconciles them in
    `assets/quality/review-report-template.md`, and provides a local recommendation. Stop for the
    human merge, release, or further-work decision.

## Parallel work
UX/UI design and architecture may run in parallel from the same brief. Conditional infrastructure
and threat modeling may run in parallel after stable architecture when neither depends on an open
decision from the other. Frontend and backend implementation may run in parallel only after READY
review and the human build gate. Frontend, backend, and security review may run in parallel after
QA PASS; operational readiness follows the applicable current-artifact evidence it consumes.

## Feedback loops
The pre-build review loop allows at most two REVISE rounds. A third unresolved outcome escalates to
the human. QA FAIL, specialist-review changes, operational-readiness REVISE, or PR-review changes
return the identified artifact, evidence, affected criteria, owner, and pass conditions; revised
work invalidates affected evidence. Each post-build return consumes one of at most three feedback
cycles. Stop at the limit without weakening criteria or silently dropping an activated review.

## Human gates
The user decides any BLOCKED product, design, architecture, security, infrastructure, or risk
question. The user must explicitly approve the reviewed brief and stable contracts before
implementation. The user decides merge, release, or further work after PR Review; no provider,
deployment, release, or notification action occurs automatically.

## Completion criteria
All named sources are accounted for; the identified brief, UX/UI, architecture, conditional
pre-build specialist artifacts, and readiness matrix are traceable and compatible; the human
approved the build gate; current-artifact implementation, QA, applicable specialist review, and
conditional operational-readiness evidence address the criteria; PR Review issued a local
recommendation; and the user received the complete evidence envelope.

## Failure and escalation
If inputs are missing, source materials conflict, security/data authority is absent, the review
loop reaches its limit, contracts are unstable, checks cannot run, operational evidence is
materially unavailable, or implementation feedback reaches its limit, stop with the evidence,
current artifacts, unresolved decisions, and options requiring user direction.
