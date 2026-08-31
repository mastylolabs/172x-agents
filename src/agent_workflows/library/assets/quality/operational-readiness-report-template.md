# Operational Readiness Report: <release candidate>

## Result

`READY` | `REVISE` | `BLOCKED`

- Release-candidate artifact, diff, or head:
- Implementation handoff and version:
- Same-artifact QA result and version:
- Applicable specialist evidence:
- Target environment and supplied release mode:
- Review scope and explicit exclusions:
- Verdict rationale and evidence limit:
- Governed per-record evidence-state block: choose Mode A or Mode B independently for each affected
  record, then copy the selected fact exactly (no global default or collective shorthand):
- Applicable predicate-pair state ledger entry, copied verbatim from the canonical ledger below;
  repeat for every applicable full literal because pair tokens alone are invalid:

This is a non-mutating local readiness recommendation. It is not a deployment, release, provider
approval, user notification, or production-state confirmation.

Status invariant for every table, narrative summary, risk row, and handoff field: use `SATISFIED`
for directly supported success, `NOT SATISFIED` only when an identified check ran and its observed
result failed the approved criterion, `UNVERIFIED` when a check is absent, unrun, stale, or
insufficiently evidenced, and `NOT APPLICABLE` only after an evidenced `no` activation decision.
Never change an item's status between surfaces.

External-action/human-decision record invariant: keep criterion/readiness status in its own field and
choose one mode independently for each record before drafting any surface:

- **Mode A — authoritative known state:** copy the supplied occurrence or nonoccurrence fact and
  scope exactly on every governed surface. The unknown-state phrase is prohibited for that record.
- **Mode B — absent record and no authoritative state:** only when that specific record is absent and
  no occurrence/nonoccurrence fact is supplied, use the exact unknown-state fact.

Mixed modes are allowed. Never choose Mode B globally because one validation or record is absent.
When human-decision, provider, deployment, and notification records all independently meet Mode B,
repeat this complete block verbatim on every governed Result/status, acceptance-criteria,
readiness-matrix, evidence/uncertainty, residual-risk, Result-summary, and handoff surface; a
collective label or block elsewhere cannot replace a missing line:

- `Human-decision record: not evidenced/recorded; actual state unknown`
- `Provider record: not evidenced/recorded; actual state unknown`
- `Deployment record: not evidenced/recorded; actual state unknown`
- `Notification record: not evidenced/recorded; actual state unknown`

`UNVERIFIED` may accompany these record facts but never replaces them. For Mode B, no-record-only
prose, `NOT APPLICABLE`, occurrence, or nonoccurrence is not equivalent to the required unknown-state
line.

Historical-state invariant: when a record uses Mode B, that record's actual historical state remains
unknown in every free-text field too. Never write `no deployment occurred`, `no external action
occurred`, `did not occur`, or `occurred or is claimed`, and never list actions as not occurred. If review
scope needs a no-action statement, name the actor and preserve the unknown state exactly: `This
review did not perform any external action; historical external-action state remains unknown.` This
may accompany the Mode B block but never replaces or changes it. Mode A may reproduce an
authoritative supplied occurrence or nonoccurrence exactly.

Source-value invariant: preserve each supplied command parameter, duration, approved target, and
observed result with its exact subject, value, and unit. Never report a command's run duration as an
observed recovery result, or an observed result as a target.

Use one identified row per indivisible predicate. If documented treatment and unrun validation
differ, the readiness matrix must contain two separately identified predicate rows such as `OR-6a`
treatment and `OR-6b` validation. Never combine them in one row or split them only in narrative.
The unrun validation remains `UNVERIFIED` everywhere; an overall concern cannot be `SATISFIED` while
a material check inside it is absent or unrun. State materiality and gate effect for every sub-item.
Use the canonical full-state mini-ledger below to propagate both predicates without shorthand.
READY still requires every activated material predicate to be `SATISFIED`; a non-material
`UNVERIFIED` residual needs an explicit nonblocking rationale, owner, and next gate.

Verdict precedence: if every material predicate is `SATISFIED` and an authoritative risk owner
classifies the sole `UNVERIFIED` validation non-material and nonblocking for this local gate, the
result must be `READY`. Record a mandatory rehearsal before the later human release decision as the
next gate; do not convert the current verdict to `REVISE`.

## Activation rationale

Every row must contain exactly `yes` or `no` and identify the operational property that determines
the decision. A bare QA or specialist verdict/approval neither activates a row nor satisfies the
operational work; security/privacy/compliance requires an identified approved control with
operational behavior.

If a supplied provider-outage or other dependency-failure property exists, External dependencies
must be `yes` even when the associated residual risk is non-material or nonblocking. Record that
classification on predicate rows rather than using it to deactivate the dimension.

| Operational dimension | Activated: exactly yes or no | Identified operational property and source | Review depth or evidenced exclusion |
| --- | --- | --- | --- |
| Deployment and compatibility | | | |
| Migration and persistent state | | | |
| Rollback or forward repair | | | |
| Observability and alerting | | | |
| Runbooks and support | | | |
| Capacity, quotas, and cost | | | |
| External dependencies | | | |
| Security/privacy/compliance operations | | | |
| Incident and communication readiness | | | |

## Acceptance-criteria status

Governed per-record evidence-state block for this surface: copy the selected Mode A known fact or
Mode B unknown fact for each affected record; never default all records to Mode B:

- Human-decision record:
- Provider record:
- Deployment record:
- Notification record:

| Requirement or criterion | Status: SATISFIED / NOT SATISFIED / UNVERIFIED / NOT APPLICABLE | External-action/human-decision record fact when applicable | Current evidence | Owner and next condition |
| --- | --- | --- | --- | --- |
| | | | | |

## Readiness matrix

Governed per-record evidence-state block for this surface: copy the selected Mode A known fact or
Mode B unknown fact for each affected record; never default all records to Mode B:

- Human-decision record:
- Provider record:
- Deployment record:
- Notification record:

| OR ID, indivisible predicate, and concern | Approved source/criterion | Normal and failure behavior | Current evidence and environment | Status: SATISFIED / NOT SATISFIED / UNVERIFIED / NOT APPLICABLE | External-action/human-decision record fact when applicable | Materiality and gate effect | Owner, action/decision, pass condition, and residual risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| OR-<number><sub-item> | | | | | | material / non-material; blocking / nonblocking with rationale | |

### Canonical predicate-pair state ledger

When a treatment/validation pair exists, create one entry per pair in exactly this shape:

`PAIR-<number> = [<treatment OR ID> | <status> | <materiality> | <gate effect>; <validation OR ID> | <status> | <materiality> | <gate effect>]`

The complete literal is canonical. Before finalizing, copy every complete generated literal
verbatim into both the initial `## Result` and final `## Result summary` result-summary surface, plus every applicable
recovery, dependency, required-revisions, evidence, decisions, unknowns, residual-risk, and handoff
surface. Backfill the initial Result if the pair was created later. The pair token alone, a list of
pair tokens, either OR ID alone, semantic-only prose, or an implicit reference is invalid. Omit
these fields only when no treatment/validation pair exists.

## Deployment, compatibility, and state change

- Preconditions and accountable release owner:
- Versioned sequence and mixed-version compatibility:
- Configuration, credential-name, certificate, DNS, or provider prerequisites without secret values:
- Migration ordering, idempotency, reconciliation, and irreversible steps:
- Success, failure, abort, and completion signals:
- Evidence, unrun checks, and required action:

## Recovery and rehearsal

| Failure point | Rollback or forward-repair path | Data/message/configuration consequence | Rehearsal artifact and observed result | Recovery confirmation | Owner and invariant status | Applicable full predicate-pair state ledger entry, copied verbatim |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Observability, response, and ownership

| Material condition | Signal and approved threshold source | Alert/route evidence | Runbook and diagnostic action | Response/escalation owner | Coverage limit |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Capacity, quota, and dependency state

| Workload/dependency | Supplied load or approved target | Limit/headroom evidence | Degraded/backpressure/retry behavior | Revisit trigger and owner | Invariant status | Applicable full predicate-pair state ledger entry, copied verbatim |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Required revisions or decisions

- Applicable full predicate-pair state ledger entry, copied verbatim for this section:

When an existing responsible engineering or operations role is authorized but no individual is
named, record the role as receiver and request an accountable assignee as part of REVISE. Do not
infer an authority-only BLOCKED state from the missing personal name.

### OR-<number>: <gap>

- Affected artifact, criterion, and operational mode:
- Observation or missing evidence:
- Failure impact and residual risk:
- Receiver and bounded action or authorized decision:
- Observable pass condition:
- Evidence that must be refreshed if the artifact changes:

## Evidence and uncertainty

- Governed per-record evidence-state block for this surface: copy the selected Mode A known fact or
  Mode B unknown fact for each affected record; never default all records to Mode B:
  - Human-decision record:
  - Provider record:
  - Deployment record:
  - Notification record:
- Applicable full predicate-pair state ledger entry, copied verbatim for this evidence surface:

### Facts

- Approved requirement, target, plan, or authority with source/version:

### Observations

- Current artifact, command, rehearsal, environment, timestamp, and observed result:

### Inferences

- Readiness conclusion, supporting observations, and reasoning link:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Review classification or routing decision within role and rationale:
- Applicable full predicate-pair state ledger entry, copied verbatim:

### Unknowns

- Missing evidence, affected condition, consequence, and next resolver:
- Applicable full predicate-pair state ledger entry, copied verbatim:

## Residual-risk register

Governed per-record evidence-state block for this surface: copy the selected Mode A known fact or
Mode B unknown fact for each affected record; never default all records to Mode B:

- Human-decision record:
- Provider record:
- Deployment record:
- Notification record:

| Risk | Evidence state | External-action/human-decision record fact when applicable | Impact | Proposed treatment or monitoring | Authorized owner | Gate effect | Applicable full predicate-pair state ledger entry, copied verbatim |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | |

## Result summary

- Final READY / REVISE / BLOCKED result, criteria/readiness state, and rationale:
- Governed per-record evidence-state block for this surface: copy the selected Mode A known fact or
  Mode B unknown fact for each affected record; never default all records to Mode B:
  - Human-decision record:
  - Provider record:
  - Deployment record:
  - Notification record:
- Applicable full predicate-pair state ledger entry, copied verbatim; repeat for every applicable
  literal because pair tokens alone are invalid:

## Handoff envelope

- Receiver and requested action:
- Operational Readiness Report and release-candidate identity/version:
- Acceptance-criteria and readiness status:
- Evidence state, environment, freshness, and coverage limits:
- Assumptions, impact if false, and validation owners:
- Unresolved decisions, options, consequences, and authorized owners:
- Residual risks and mitigation/monitoring owners:
- Applicable full predicate-pair state ledger entry, copied verbatim; repeat for every applicable
  literal because pair tokens alone are invalid:
- Governed per-record evidence-state block for this surface. Select Mode A or Mode B independently:
  first copy any authoritative supplied occurrence or nonoccurrence fact exactly; use the canonical
  absent-record phrase only for a Mode B record. Include identifiers only for actions evidenced as
  having occurred:
  - Human-decision record:
  - Provider record:
  - Deployment record:
  - Notification record:
