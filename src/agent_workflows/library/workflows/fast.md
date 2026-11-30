---
id: fast
name: Fast Lane Workflow
description: Tier-1 lightweight delivery for bugfixes, UI polish, docs, and small scoped refactors.
version: 1
---
## Purpose
Ship a small, low-risk Tier-1 change quickly with clean focused verification and independent review, without multi-stage ceremony.

## Inputs
A bounded bugfix, UI polish, doc update, or small refactor with clear expected behavior and no Tier-3 security, migration, or architecture triggers.

## Participating agents
- `engineer`
- `verifier`

## Flow
1. Confirm the task is genuinely Tier 1 (low risk, stable contracts). If it introduces new UX architecture, migrations, auth/secrets, or external egress, route to `dev` or `product`.
2. `engineer` (`standard` tier; `fast` tier for trivial docs/config) implements the smallest coherent diff, runs focused checks plus the active language gate once, records `agents resources gate-digest`, and confirms zero leaked temp directories.
3. `verifier` (`standard` tier) confirms independence, verifies the gate digest on the exact artifact, runs targeted behavioral/boundary/UI checks (without redundantly recompiling unchanged code), and returns `APPROVED` or `CHANGES_REQUESTED` in `assets/verification-report-template.md`.
4. On `APPROVED`, present the concise diff summary, runnable verification notes, and local recommendation for the human merge decision.

## Parallel work
Sequential by default (`engineer` then `verifier`); only 2 roles run.

## Feedback loops
`CHANGES_REQUESTED` returns bounded `MF` evidence to `engineer`. Cap at **2 return cycles**; stop and escalate to the human owner without weakening criteria.

## Human gates
The human decides merge and any escalated product/scope ambiguity. No automatic push or merge occurs.

## Completion criteria
Scoped diff passes active gate with recorded digest, `verifier` returns `APPROVED` with no unresolved `MF`/`Q`, workspace is clean, and the human receives the local recommendation.

## Failure and escalation
If Tier-2/3 risk emerges, gates cannot run, or 2 feedback cycles are exhausted, stop and report exact observations, artifacts, and options to the human owner.
