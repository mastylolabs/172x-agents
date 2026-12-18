---
id: product
name: Product Delivery Workflow
description: Tier-3 design-first workflow from product vision through visual prototype, lean architecture, vertical slices, and owner acceptance.
version: 1
---
## Purpose
Turn a product idea or major Tier-3 initiative into a high-craft, usable, secure application—prioritizing visual/UX validation, concise architecture, iterative runnable vertical slices, and early owner acceptance over document accumulation.

## Inputs
The product vision or initiative request, target user context, constraints, repository paths, and known security, commercial, or operational boundaries.

## Participating agents
- `brief-planner`
- `product-designer`
- `system-architect`
- `security-specialist`
- `codebase-auditor`
- `engineer`
- `verifier`
- `operations-reviewer`

## Flow
1. `brief-planner` (`fast` tier) frames the problem, target user, scope, non-goals, testable `AC-*` criteria, and Tier-3 triggers in `assets/brief-template.md`.
2. `product-designer` (`standard` tier) creates a concrete visual/UX design—layout hierarchy, primary user flows, reachable states, and an interactive concept or walkthrough (`assets/design-architecture-template.md`).
3. **Owner Design Gate:** Stop with the brief and visual/UX concept for owner validation (`proceed`, `revise`, or `stop`) before deep technical planning.
4. `system-architect` (`deep` tier) defines minimal system boundaries, typed contracts, dependencies, and vertical-slice sequencing (plus workload-grounded infra/cost only when material). Run `security-specialist` (`deep` tier) in parallel or immediately after when trust boundaries, auth, secrets, external egress, or financial actions apply.
5. `codebase-auditor` (`deep` tier) performs a single independent readiness check (`READY` / `REVISE` / `BLOCKED`, max 2 revisions) verifying brief, UX, architecture, and security controls agree.
6. **Owner Build Gate:** Stop for explicit human approval of the first bounded vertical slice before coding begins.
7. Execute **1–2 vertical slices at a time**: `engineer` (`standard` tier) runs `agents resources check`, builds the runnable vertical slice, runs the active gate once, and records `agents resources gate-digest`; `verifier` (`standard` tier) independently verifies behavior, code quality, and real UX (`assets/verification-report-template.md`).
8. **Owner Usability Checkpoint:** Present the launchable build and 3–5 step walkthrough to the owner after every 1–2 slices before expanding scope; keep non-code docs/evidence `<= 0.5x` source size and retained rollback builds `<= 2`.
9. Before release, activate `security-specialist` and `operations-reviewer` **only** for triggered Tier-3 security, migration, or production-operability surfaces, then stop for the **Owner Release Gate**.

## Parallel work
`system-architect` and `product-designer` refinements may run in parallel once the brief is stable. Post-build `security-specialist` and `operations-reviewer` may run in parallel on the same `verifier`-approved artifact.

## Feedback loops
Pre-build readiness allows at most **2 `REVISE` rounds**. Post-build verification allows at most **2 review-return cycles** per slice. Escalate to the human owner at the cap without weakening criteria.

## Human gates
Three explicit owner gates: (1) Design/Product validation after step 2, (2) Build approval after step 5, and (3) Usability/Release acceptance on runnable builds in steps 8–9.

## Completion criteria
Owner approved design and build gates, vertical slices are integrated and runnable with passing gates and `verifier` approval, triggered Tier-3 security/ops checks are `APPROVED`/`READY`, resource budgets hold, and the owner accepted the runnable product.

## Failure and escalation
If inputs conflict, resource ceilings are breached, gates cannot run, or feedback caps are reached, stop with exact evidence, current runnable artifact identity, and smallest owner options.
