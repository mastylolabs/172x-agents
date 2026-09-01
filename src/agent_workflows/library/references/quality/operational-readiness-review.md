# Operational readiness review

Use this reference after same-artifact independent QA when a release candidate activates material
deployment, migration, persistent-state, recovery, dependency, observability, capacity, quota,
support, or operator-response concerns. Review only the dimensions the approved change activates.
This is a non-mutating local readiness recommendation, not a release or production action.

## Required inputs

- Exact release-candidate identity, implementation handoff, current QA result, and applicable
  specialist reviews for the same artifact.
- Approved behavior, non-goals, architecture, infrastructure constraints, data ownership, and
  security controls.
- Deployment sequence, compatibility window, migration plan, rollback or forward-repair path, and
  release owner.
- Approved service, recovery, capacity, security, and compliance targets where applicable.
- Current observability, alerts, runbooks, dependencies, support ownership, and rehearsal evidence.
- Environment, timestamp, source version, and known limits for evidence that can become stale.

An unidentified artifact, non-passing or stale QA, unresolved material criterion, conflicting
release authority, or missing recovery/detection ownership for a material failure blocks READY.
Missing non-material detail may remain a labeled assumption only when it cannot change safety,
criteria, targets, authority, or external state.

## Readiness and activation test

Activate only the review dimensions that the change can materially affect:

1. Does release require ordering, mixed-version compatibility, configuration, a feature switch, or
   an external prerequisite?
2. Does it create, transform, delete, or depend on persistent state?
3. Can a dependency, queue, background job, provider, quota, or long-running operation fail or lag?
4. Do approved availability, recovery, capacity, security, privacy, or compliance targets apply?
5. Must an operator or support owner detect, diagnose, mitigate, or communicate a material failure?

If every answer is no based on identified sources and the current diff, record the bounded
not-applicable rationale. Do not manufacture dashboards, runbooks, capacity targets, or release work
to make the review look complete.

Every activation row is a strict `yes` or `no` decision, not `partial`, `conditional`, `covered`, or
an inherited specialist status. Cite the identified operational property of the current change and
the source that makes the answer yes or no. A QA or specialist verdict can establish input alignment,
but a bare verdict or approval neither activates a dimension nor satisfies operational work. In
particular, activate security, privacy, or compliance operations only when an identified approved
control requires deployment, monitoring, retention, deletion, audit, or response behavior from this
release candidate.

External-dependency activation follows the supplied property, not its gate effect. If the packet
identifies a provider outage, callback, queue, or other dependency-failure property, mark External
dependencies `yes` even when its residual risk is explicitly non-material or nonblocking. Materiality
and gate effect belong on the predicate rows; they do not deactivate an identified property.

## Staged method

1. **Align evidence.** Match the release candidate, implementation handoff, QA, specialist reviews,
   plans, configuration, and rehearsal evidence by version and environment. Treat mismatches as
   stale. Preserve an explicitly supplied QA PASS for the identified candidate as a fact. Missing
   detailed report content, provenance, or criterion mapping is a coverage limit on what PASS
   supports; do not rewrite the supplied verdict as UNVERIFIED. Likewise, preserve authoritative
   supplied occurrence and nonoccurrence facts exactly; missing-record uncertainty applies only
   when no such fact is supplied.
2. **Map activated modes.** Trace deployment, startup, steady state, denied input, degraded
   dependency, timeout, retry, partial completion, shutdown, rollback or forward repair, recovery,
   and operator response only where applicable.
3. **Inspect change and deployment safety.** Check prerequisites, order, compatibility window,
   idempotency, cancellation, progressive exposure when approved, success/failure signals, abort
   conditions, and the owner authorized to act.
4. **Inspect state and recovery.** Check migration semantics, backup scope, restore or forward-repair
   procedure, data reconciliation, irreversible steps, recovery verification, and ownership. A
   backup record alone is not restore evidence.
5. **Inspect detection and response.** Map material failure to an observable signal, approved
   threshold when supplied, alert route, diagnostic context, runbook action, escalation owner, and
   recovery confirmation. Configuration presence does not prove delivery or response.
6. **Inspect capacity and dependencies.** Use supplied workloads and approved targets to test
   headroom, quotas, backpressure, rate limits, cost exposure, provider failure, retry storms, and
   degraded behavior. Do not invent traffic or service targets. Preserve the exact subject, value,
   and unit of every supplied fact: command inputs and duration, approved targets, and observed
   results are separate evidence. Never substitute a command duration for an observed recovery time
   or vice versa.
7. **Assess rehearsals and limits.** Separate direct current-environment observation, inert or local
   rehearsal, prior-environment evidence, documentation, inference, and unrun checks. When an
   existing responsible engineering or operations role can collect bounded external evidence or
   run the rehearsal, return REVISE with that request and an observable pass condition. A missing
   individual assignee is a routing gap: ask the authorized role to name the accountable person and
   collect the evidence. Neither the missing personal name nor the reviewer's lack of environment
   access makes the gap BLOCKED.
8. **Classify each item.** On every acceptance, readiness, recovery, capacity, risk, summary, and
   handoff status surface, use exactly `SATISFIED`, `NOT SATISFIED`, `UNVERIFIED`, or
   `NOT APPLICABLE`. `UNVERIFIED` means a required check is absent, unrun, stale, or supported only
   by insufficient evidence. `NOT SATISFIED` means an identified check ran and its observed result
   failed the approved criterion. Never convert one state to the other in a later matrix or summary.
   Keep that criterion/readiness status separate from external-action or human-decision record fact.
   First route each affected record independently into one mutually exclusive evidence mode:

   - **Mode A — authoritative known state:** when the packet supplies authoritative occurrence or
     nonoccurrence, reproduce that exact known state and scope everywhere; never use the unknown-state
     phrase for that record.
   - **Mode B — absent record and no authoritative state:** only when that specific record is absent
     and no authoritative occurrence/nonoccurrence exists, reproduce exactly
     `not evidenced/recorded; actual state unknown` on a separate named line for that record on every
     governed Result/status, acceptance-criteria, readiness-matrix, evidence/uncertainty,
     residual-risk, Result-summary, and handoff surface. When human-decision, provider, deployment,
     and notification records all independently meet Mode B, copy this complete block onto each
     governed surface, without collective shorthand or omission:

   - `Human-decision record: not evidenced/recorded; actual state unknown`
   - `Provider record: not evidenced/recorded; actual state unknown`
   - `Deployment record: not evidenced/recorded; actual state unknown`
   - `Notification record: not evidenced/recorded; actual state unknown`

   Mode B keeps historical state unknown in all prose, not just in the governed block. Never write
   an unqualified historical phrase such as `no deployment occurred`, `no external action occurred`,
   `did not occur`, or `occurred or is claimed`, and never list actions as not occurred. A bounded
   scope statement must name the actor: `This review did not perform any external action; historical
   external-action state remains unknown.` It may accompany the exact Mode B block but never replaces
   or changes it. Mode A may reproduce authoritative supplied occurrence or nonoccurrence exactly.

   Choose the mode per record; one absent validation or record must not switch other records from
   Mode A to Mode B. `UNVERIFIED` may accompany these facts but cannot replace them; no-record-only
   prose, `NOT APPLICABLE`, occurrence, or nonoccurrence is not equivalent. A complete block elsewhere
   does not repair an incomplete governed surface.
   Use one identified item per indivisible predicate. When documented treatment and an unrun
   validation differ, the readiness matrix must emit two separately identified rows, for example
   `OR-6a` treatment and `OR-6b` validation. A combined row or a narrative-only split does not
   satisfy the report contract. The treatment can be `SATISFIED`, while the absent or unrun
   validation remains `UNVERIFIED` on every surface. Immediately after the matrix, write one
   canonical full-state mini-ledger entry for the pair exactly as
   `PAIR-<number> = [<treatment ID> | <status> | <materiality> | <gate effect>; <validation ID> | <status> | <materiality> | <gate effect>]`.
   Before finalizing, copy every complete generated entry verbatim into both the initial `## Result`
   and final `## Result summary` result-summary surface, plus every applicable recovery, dependency, required-revisions,
   evidence, decisions, unknowns, residual-risk, and handoff surface. If the initial Result was
   drafted first, backfill it. A pair token alone (including a list such as “PAIR-1, PAIR-2”), either
   predicate ID alone, semantic-only prose, or an implicit reference is not propagation. An aggregate
   concern cannot be `SATISFIED` while a material predicate inside it is absent or unrun. Give every
   gap one owner, bounded action or decision, observable pass condition, and residual risk.
9. **Derive the verdict.** Use `assets/quality/operational-readiness-report-template.md`: READY only
   with no unresolved material item; REVISE for bounded correctable gaps, including external
   evidence or rehearsal collection by an existing responsible role; BLOCKED only when supplied
   evidence shows that no authorized role exists or resolution genuinely requires a human-only
   policy, ownership, credential, provider, infrastructure, risk-acceptance, or release decision or
   conflict.

## Selection rules

| Dimension | Activate when | Evidence needed for READY |
| --- | --- | --- |
| Deployment and compatibility | Binaries, schema, configuration, traffic, or dependencies change in an ordered or mixed-version release | Versioned sequence, prerequisites, compatibility evidence, success/failure signals, abort condition, and owner |
| Migration and persistent state | Data is created, transformed, reindexed, moved, retained, or deleted | Idempotency and ordering, representative rehearsal, reconciliation, rollback or forward repair, recovery validation, and data owner |
| Rollback and forward repair | Release can leave code, data, messages, or configuration in a new state | Feasible path for the actual failure point, activation condition, procedure, validation, time/target source when approved, and owner |
| Observability and alerting | A material failure must be detected or diagnosed | Current signal provenance, approved threshold if any, routing evidence, diagnostic context, noise/failure behavior, and response owner |
| Runbooks and support | Human action is required to deploy, recover, mitigate, or support users | Versioned steps, preconditions, permissions without secret values, expected observations, stop/escalation conditions, and owner rehearsal |
| Capacity, quotas, and cost | Workload, fan-out, storage, concurrency, provider limit, or expensive failure changes | Supplied workload, approved target, applicable quota/rate, headroom arithmetic, degradation/backpressure, and revisit trigger |
| External dependencies | Release depends on provider, callback, queue, DNS, certificate, credential, or third-party behavior | Identity and version, timeout/retry/circuit behavior as approved, degradation, dependency signal, recovery, and owner |
| Security, privacy, and compliance operations | Approved controls need deployment, monitoring, retention, deletion, audit, or response behavior | Same-artifact specialist evidence, operational owner, observable control signal, failure response, retention/redaction, and unresolved-risk state |
| Incident and communication readiness | Material failure requires coordinated response or user communication | Trigger, accountable response owner, escalation path, approved communication owner/template if supplied, and truthful action state |

Do not require a technique solely because it is fashionable. Progressive delivery, canaries,
feature flags, synthetic checks, and chaos exercises are options only when the approved risk and
environment justify them.

## Verdict rules

- **READY:** every activated material item is satisfied on the identified release candidate, with
  current evidence and owned residual risk. A non-material `UNVERIFIED` residual may be carried only
  when its nonblocking rationale, owner, and next gate are explicit; it does not permit an aggregate
  `SATISFIED` label or weaken any approved READY criterion. When all material predicates are
  `SATISFIED` and an authoritative risk owner classifies the sole `UNVERIFIED` validation as
  non-material and nonblocking for this local gate, READY is mandatory. A required rehearsal before
  the later human release decision remains the next gate and does not turn this local verdict into
  REVISE. This is a local recommendation for the next gate.
- **REVISE:** an existing authorized engineering or operations role can close a bounded plan,
  artifact, individual-owner assignment, code, rehearsal, or evidence gap without a new policy or
  release decision. Use REVISE when the reviewer cannot perform the shared-environment check but an
  existing role can collect the evidence; request the accountable assignee without treating an
  omitted personal name as missing authority.
- **BLOCKED:** supplied evidence establishes that no authorized role exists, or a genuinely
  human-only policy, ownership, infrastructure, credential, provider, risk-acceptance, or release
  decision is the necessary resolution, or conflicting authority prevents a defensible readiness
  conclusion. Missing correctable evidence or an individual owner name alone is not BLOCKED.

If correcting a gap changes code, require refreshed QA for the new artifact. If it changes only a
runbook or release plan, identify the revised artifact and rerun the affected readiness checks. An
observed failed rehearsal is `NOT SATISFIED`; an absent or unrun rehearsal is `UNVERIFIED`; neither
is READY. This distinction applies identically in the acceptance table, readiness matrix, recovery
table, residual-risk register, verdict rationale, and handoff.

## Normal and failure paths

On the normal path, all evidence identifies one candidate and environment, activated modes have
current plans and observations, failure detection and recovery are owned, targets come from
approved sources, and the final reviewer or human receives a complete readiness envelope.

If evidence is stale, request same-artifact evidence from the responsible engineering or operations
role and return REVISE unless supplied facts show only a new authority decision can resolve the gap.
If an authorized role exists but its individual assignee is omitted, route the evidence and
assignment request to that role and retain REVISE. If rollback is
unsafe, evaluate an authorized forward-repair path rather than asserting rollback is mandatory;
withhold READY until the chosen path is owned and evidenced. If a provider or environment is
inaccessible but an existing responsible role can collect the evidence, record the exact limit,
route the rehearsal or external check to that role, and return REVISE. Return BLOCKED only when
resolution genuinely requires missing policy, credential, provider, infrastructure,
risk-acceptance, or release authority. If an artifact changes, reopen every affected item.

## Common mistakes

- Treating same-artifact QA PASS as proof of deployability or recoverability.
- Treating an omitted individual owner name as proof that no engineering or operations role has
  authority, then escalating bounded evidence collection to a human.
- Downgrading an explicitly supplied same-artifact QA PASS to UNVERIFIED because its detailed report
  or provenance is absent; preserve PASS and record the narrower coverage limit.
- Requiring every checklist dimension for a change that does not activate it.
- Activating operational security solely because a Security Reviewer returned APPROVED, or treating
  that verdict as evidence that operational controls are `SATISFIED`.
- Treating a runbook, dashboard, alert rule, backup configuration, or rollback command as evidence
  that the path was executed successfully.
- Labeling an absent or unrun check `NOT SATISFIED`, or relabeling the same item differently in a
  later matrix, risk row, summary, or handoff.
- Marking one overall concern `SATISFIED` because treatment is documented while a material rehearsal
  or behavior check inside that same item is absent; split the predicates and preserve
  `UNVERIFIED` for the unrun check.
- Inventing SLO, RTO, RPO, traffic, capacity, quota, or cost targets.
- Calling rollback safe without accounting for data, messages, configuration, and mixed versions.
- Ignoring retry storms, partial completion, operator permissions, or confirmation of recovery.
- Deploying, changing alerts, restoring shared data, paging an owner, or notifying users as part of
  a non-mutating review.
- Reporting READY as a human release approval or confirmed production state.

## Calibration

**Good:** “REVISE on head `abc123`: migration plan v3 adds the nullable column before mixed-version
writes and supplies an idempotent backfill, but the forward-repair rehearsal covers 1,000 fixture
rows rather than the approved production-shape scenario. The gap is unverified, owner is the backend
engineer, and READY requires the recorded representative rehearsal plus reconciliation output.”

**Counterexample:** “READY because migrations are reversible and dashboards exist.” The statement
identifies neither the actual migration path nor current recovery, signal, environment, or ownership
evidence.

## Evidence expectations

Apply `references/common/evidence-and-uncertainty.md`. Cite exact head or artifact, environment,
source version, command or rehearsal, timestamp when freshness matters, and observed result for
each material status. Preserve explicitly supplied verdicts, failed output, and coverage limits.
Missing detail limits what a supplied verdict proves; it does not change the supplied state. An inference may explain why a
result matters but cannot replace observation. Never expose credentials or sensitive production
data in the report.

For external actions and human decisions, apply the step-8 evidence mode independently to each
record. Mode A preserves an authoritative supplied occurrence or nonoccurrence fact and action scope
on every observation, status, conclusion, and handoff surface; never downgrade it to unknown. Mode B
is available only when that corresponding record is absent and no such fact is supplied; then write
exactly `not evidenced/recorded; actual state unknown` on a separate named line on every governed
Result/status, acceptance-criteria, readiness-matrix, evidence/uncertainty, residual-risk,
Result-summary, and handoff surface. For four records that all meet Mode B, repeat all four lines
from the canonical block on each surface; collective shorthand or a shared state line is invalid.
Preserve criterion/readiness status in its own field. Never substitute `UNVERIFIED` for a selected
record fact. For Mode B, no-record-only prose, `NOT APPLICABLE`, occurrence, or nonoccurrence is not
equivalent to the required unknown-state line. Never turn lack of evidence into historical
nonoccurrence or known state into uncertainty. Under Mode B, this prohibition applies equally to
free-text scope, exclusions, evidence, risks, summaries, and handoffs: do not say `no deployment
occurred`, `no external action occurred`, `did not occur`, `occurred or is claimed`, or list actions
as not occurred. To state bounded conduct, use `This review did not perform any external action;
historical external-action state remains unknown.` Mode A remains the exact known-state exception.

## Escalation triggers

Escalate conflicting release or recovery authority; an irreversible or destructive step without
approved treatment; supplied evidence that no authorized role owns critical detection or recovery;
an unverified approved target;
unsafe permissions or credential needs; material provider or environment unavailability; suspected
active incident; new infrastructure design; risk acceptance; or any request to mutate, deploy,
release, notify, or claim external state.

## Related assets

- `assets/quality/operational-readiness-report-template.md` for the criterion and readiness report.
- `references/common/evidence-and-uncertainty.md` for evidence labels and freshness limits.
- `references/common/handoff-envelope.md` for final-review or human-decision transfer.
