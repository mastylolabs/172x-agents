# Architecture: <title>

## Result and identity

- Architecture ID/version:
- Status: DRAFT / READY_FOR_REVIEW / BLOCKED / SUPERSEDED
- Source brief (`BR/AC`) or specification (`REQ/AC`), version, and recorded pre-build gate state:
- UX/UI artifact and version:
- Current repository/revision inspected:
- Decision owner and intended receivers:
- Human build-gate state:
- Replaces or depends on:

## Scope, goals, and non-goals

- Observable outcome:
- In-scope journeys and boundaries:
- Goals:
- Non-goals:

## Sourced constraints and non-functional needs

| Constraint or outcome | Source/version | Measurement boundary | Status | Owner or unknown |
| --- | --- | --- | --- | --- |
| | | | confirmed / assumed / unknown / conflicting | |

Do not turn “fast,” “scalable,” “secure,” or “reliable” into a target without an authoritative
outcome and measurement boundary.

## Source-to-contract traceability

| Source IDs (`BR/AC` or `REQ/AC`) | UX/UI flow and state/data need | Owning component or boundary | Interface/data/authorization contract | Failure/recovery contract | Criterion status and evidence |
| --- | --- | --- | --- | --- | --- |
| | | | | | satisfied / not satisfied / unverified / not applicable |

Preserve source IDs and artifact versions. Architecture may refine contracts but must not silently
redefine product or UX/UI behavior. Record a blocking decision separately from criterion status.

## Current and target context

- Current boundaries, owners, dependencies, and evidence:
- Proposed boundary changes and rationale:
- External systems and trust boundaries:

Add `assets/platform/system-context-template.mmd` only when it clarifies a material boundary or
ownership decision. Identify the resulting diagram artifact/version here.

## Components, ownership, and contracts

| Component/boundary | Responsibility | Owns | Interfaces/consumers | Operating owner | Evidence or decision |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

For each activated interface, define actors and authorization, validation, success and stable
errors, source of truth, ordering/consistency/idempotency, timeouts/retries, compatibility,
sensitive-data handling, and consumer-visible recovery.

## Data and state lifecycle

- Sources of truth and schema ownership:
- Classification, residency, retention, minimization, and deletion sources:
- Consistency, ordering, idempotency, and replay behavior:
- Migration/backfill and mixed-version behavior:
- Backup, restore, rollback, or forward-repair ownership:

## Critical flows and failure/recovery

| Flow | Normal path | Failure/overload | Detection | Safe/user-visible response | Recovery and owner | Evidence/unknown |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Use `assets/platform/event-flow-template.mmd` or `assets/platform/container-template.mmd` only when
the selected diagram improves a material flow, runtime-boundary, or recovery decision. Identify the
resulting artifact/version.

## Security lifecycle

- Authoritative security policy and data-classification sources:
- Activated assets, identity paths, privileged operations, and trust boundaries:
- Required preventive, detective, and recovery properties:
- Threat/control contract ID/version and state, when activated:
- Control-verification criteria and owning QA/reviewer:
- Unresolved policy, risk-acceptance, or architecture decisions:
- Residual security risk and authorized owner:

## Infrastructure and operating dependencies

- Material hosting, environment, capacity, quota, recovery, or cost decision:
- Infrastructure Assessment ID/version and state, when activated:
- Assumptions that could change architecture readiness:
- Production evidence gaps and operating owner:

## Rollout, compatibility, and recovery

- Deployment sequence and compatibility window:
- Migration/backfill and validation:
- Observation and failure detection:
- Rollback or forward repair:
- Measurable revisit trigger:

## Consequential decisions

| Decision/ADR | Owner | Alternatives | State | Evidence/rationale | Reversibility/revisit trigger |
| --- | --- | --- | --- | --- | --- |
| | | | proposed / accepted / blocked / superseded | | |

Use `assets/platform/architecture-decision-record-template.md` for each expensive-to-reverse
choice. Do not imply that proposed architecture is human-approved.

## Implementation criteria

| Criterion | Responsible receiver | Observable pass condition | Required evidence | Dependency/gate |
| --- | --- | --- | --- | --- |
| ARCH-1 | | | | |

## Evidence and uncertainty ledger

### Facts

- Authoritative input at its recorded gate state or source-backed fact and location/version:

### Observations

- Repository, interface, operating, or experiment detail directly inspected:

### Inferences

- Conclusion, supporting evidence, reasoning link, and applicability limit:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Architecture decision, authorized owner, alternatives, and rationale:

### Unknowns

- Missing evidence or decision, consequence, and next resolver:

## Acceptance-criteria status

| Criterion ID | Status | Evidence | Blocker/owner, if separate |
| --- | --- | --- | --- |
| | satisfied / not satisfied / unverified / not applicable | | |

## Residual risks and unresolved decisions

| Risk or decision | Evidence state | Impact | Mitigation or option | Authorized owner/state |
| --- | --- | --- | --- | --- |
| | | | | |

## Human and external-action state

- Human decisions actually made:
- Design/architecture readiness state:
- Build-gate state:
- Provider, procurement, deployment, or release actions actually performed:
- Explicitly pending actions:

## Handoff envelope

- Receiver and requested action:
- Architecture and source-artifact versions:
- Acceptance-criteria status:
- Evidence state and coverage limits:
- Assumptions and impact if false:
- Unresolved decisions and owners:
- Residual risks and recovery notes:
- Actual human/external-action state:
