---
id: dev
name: Development Workflow
description: Tier-2 vertical slice delivery with risk triage, design-first UX craft, runnable verification, and conditional Tier-3 escalation.
version: 4
---
## Purpose
Deliver a complete, runnable Tier-2 vertical feature slice with high UX craft, independent verification, deterministic resource hygiene, and early owner acceptance.

## Inputs
The feature request, repository context, active language gate (`.172x/contexts.toml` when present), and any relevant constraints or prior artifacts.

## Participating agents
- `brief-planner`
- `product-designer`
- `engineer`
- `verifier`
- `system-architect`
- `security-specialist`
- `operations-reviewer`

## Flow
1. `brief-planner` (`fast` tier) produces a concise brief (`assets/brief-template.md`) with testable `AC-*` criteria, non-goals, and explicit Tier 1/2/3 risk classification. Route trivial Tier-1 work to `fast` and new-product Tier-3 work to `product`.
2. For user-facing slices, `product-designer` (`standard` tier) defines visual hierarchy, reachable states, accessibility, and a 3–5 step owner usability walkthrough before coding. Skip for pure backend/CLI internals.
3. Activate `system-architect` (`deep` tier) or `security-specialist` (`deep` tier) before implementation **only** when the slice alters system boundaries, persistence schemas, auth/secrets, external egress, or irreversible actions.
4. `engineer` (`standard` tier) runs `agents resources check` before heavy native builds/worktrees, implements the vertical slice cleanly, runs the active gate once, records `agents resources gate-digest`, and verifies the runnable app/CLI.
5. `verifier` (`standard` tier) independently verifies the exact artifact (reusing the verified gate digest on unchanged trees to focus on behavioral, negative, and real UI/UX checks) and emits `assets/verification-report-template.md`.
6. Activate `security-specialist` or `operations-reviewer` after `verifier` **only** when Tier-3 security or stateful deployment/recovery triggers apply.
7. On `APPROVED`, stop for the human owner with the concise verification report and runnable walkthrough (launch command + 3–5 steps) for merge and usability acceptance.

## Parallel work
When Tier-3 triggers activate, `product-designer` and `system-architect` may run in parallel from the same brief; post-build `security-specialist` and `operations-reviewer` may run in parallel once `verifier` passes on the same artifact.

## Feedback loops
`CHANGES_REQUESTED` returns exact `MF` findings and pass conditions to `engineer`. Cap at **2 review-return cycles** before escalating to the human owner; never weaken criteria.

## Human gates
The human decides any unresolved product/policy ambiguity, approves Tier-3 architecture/security trade-offs when triggered, and decides usability acceptance and merge after `APPROVED`.

## Completion criteria
All `AC-*` criteria have current-artifact evidence, `verifier` (plus any triggered Tier-3 specialist) returned `APPROVED`/`READY`, resource/temp hygiene is clean, and the owner received a runnable walkthrough and local recommendation.

## Failure and escalation
If resource budgets fail, gates cannot run, Tier-3 scope blocks progress, or 2 feedback cycles are exhausted, stop and report exact observations, artifacts, and options to the human owner.
