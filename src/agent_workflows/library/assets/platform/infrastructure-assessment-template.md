# Infrastructure Assessment: <decision title>

For a decision-grade recommendation, complete every activated section. For an explicitly requested
quick directional assessment, retain artifact identity and decision; facts/assumptions/unknowns;
workload arithmetic; comparable options; the stack by mode; cost basis and formulas; emulator
fidelity when applicable; POC thresholds and production gaps; evidence limits; residual risks;
actual external-action state; and the handoff. Remove empty or inapplicable sections rather than
returning an unfilled template.

## Artifact identity

- Assessment ID/version:
- Status: DRAFT / READY_FOR_REVIEW / BLOCKED / SUPERSEDED
- Authoring role: `principal-infrastructure-architect`
- Decision owner:
- Authoritative brief (`BR/AC`) or specification (`REQ/AC`), version, and recorded pre-build gate state:
- Architecture/ADR versions:
- Modes in scope: local development / CI / POC / production
- Provider region(s), currency, and pricing basis:
- Evidence/pricing retrieval timestamp:

## Executive decision

- Recommended option:
- Why it wins under the confirmed workload and constraints:
- Decision this assessment supports:
- What is explicitly not approved or proven:
- Human decision required:

## Scope, outcomes, and non-goals

### Required outcomes and acceptance criteria

| `BR/AC` or `REQ/AC` ID | Mode | Measure and boundary | Source/version and gate state | Status |
| --- | --- | --- | --- | --- |
| | | | | confirmed / assumed / unknown / conflicting |

### Non-goals

-

### Hard constraints and preferences

| Constraint | Hard/preference | Modes | Owner/source | Consequence |
| --- | --- | --- | --- | --- |
| | | | | |

## Evidence and uncertainty

### Facts

- Authoritative statements with source/version/location and recorded authority or gate state.

### Observations

- Direct repository, environment, provider, experiment, or billing observations with date/version.

### Inferences

- Conclusion, supporting facts/observations, reasoning, confidence, and limit.

### Assumptions

| Assumption | Scenario/mode | Rationale | Impact if false | Validation method/owner |
| --- | --- | --- | --- | --- |
| | | | | |

### Decisions

| Decision | Owner | State | Rationale/evidence | ADR or record | Revisit trigger |
| --- | --- | --- | --- | --- | --- |
| | | proposed / approved / rejected / deferred | | | |

### Unknowns

| Unknown | Why it matters | Could change winner? | Smallest evidence needed | Owner/deadline |
| --- | --- | --- | --- | --- |
| | | | | |

## Current environment

- Existing components and environments:
- Data/control/trust boundaries:
- Current operating owner and support model:
- Existing cost/usage evidence:
- Reusable capabilities:
- Constraints, debt, and exit obligations:

## Workload model

State the provider byte convention, days/month, hours/month, growth horizon, accepted unique
records, stored-byte overhead/copies, billable operation-attempt multipliers, and whether values are
observed, supplied, derived, or assumed. Never use a retry factor to inflate retained bytes.

| Driver | Low | Base | High | Unit/formula | Source/rationale | Sensitivity |
| --- | ---: | ---: | ---: | --- | --- | --- |
| Events or requests/day | | | | | | |
| Mean/p95 payload | | | | bytes | | |
| Accepted unique records and logical bytes | | | | records / bytes | | |
| Stored overhead and copy multipliers | | | | stored bytes/accepted byte / copies | | |
| Projection and compressed fractions | | | | projected/logical / compressed/uncompressed | | |
| Planned and attempted billable operations | | | | operations / attempted-per-planned | | |
| Peak requests/second and peak duration | | | | | | |
| Retention and monthly growth | | | | | | |
| Reads/queries per month | | | | | | |
| Bytes scanned per query | | | | | | |
| Compute memory/vCPU and duration | | | | | | |
| Ingress/inter-zone/region/internet transfer | | | | | | |
| Log/metric/trace bytes | | | | | | |

### Derived workload arithmetic

```text
<show formulas with units and rounding>
```

## Data and lifecycle design

- Canonical source of truth/evidence:
- Event identity, schema/version, ordering, idempotency, late/replay behavior:
- Raw versus derived/analytical representations:
- Format selection and why it fits access patterns:
- Object/file size, batching, compaction, and partition strategy:
- Retention, lifecycle, versioning, immutability/legal hold, deletion, and recovery:
- Sensitive data, residency, minimization, access separation, and export:
- Schema migration, backfill, replay, and data exit:

## Options considered

Eliminate hard-constraint failures before comparing preferences. Use the same workload, quality,
region, pricing basis, and time horizon for every option.

| Dimension | Existing option | Candidate A | Candidate B | Evidence/limit |
| --- | --- | --- | --- | --- |
| Functional and contract fit | | | | |
| Local/CI feedback and delivery | | | | |
| Reliability, durability, and recovery | | | | |
| Security, privacy, residency, compliance | | | | |
| Performance, quotas, and scaling unit | | | | |
| Monthly resource cost | | | | |
| Operating burden and TCO | | | | |
| Portability, lock-in, and exit | | | | |
| Migration/rollback and reversibility | | | | |

### Rejected alternatives

| Option | Rejection reason or lost trade-off | Evidence | Revisit condition |
| --- | --- | --- | --- |
| | | | |

## Recommended stack by mode

| Mode | Component/service and version | Responsibility | Owns/processes | Interface | Why this choice | Operating owner |
| --- | --- | --- | --- | --- | --- | --- |
| Local development | | | | | | |
| CI | | | | | | |
| POC | | | | | | |
| Production candidate | | | | | | |

### Critical flows and failure/recovery

| Flow | Normal path | Failure/overload | Detection | Safe response | Recovery/RPO/RTO | Owner/evidence |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

### Security and compliance implications

- Trust/account/network boundaries:
- Authentication/authorization and least privilege:
- Encryption/key/secrets ownership:
- Auditability, retention, tamper protection, and evidence limits:
- Threat model or security review needed:

### Operations and observability

- Deployment and environment promotion:
- Logs, metrics, traces, alarms, dashboards, and runbooks tied to failures:
- Capacity/quota monitoring:
- Backup/restore and recovery test:
- Patch/upgrade/support/on-call responsibility:

## Local cloud/emulator fidelity

Complete when a local AWS/cloud emulator such as Floci is proposed. Pin version/image and use dummy
credentials plus explicit endpoint isolation.

| Required service/path | Exact operation/integration | Emulator version evidence | Local/CI test | Real-provider evidence still needed | Limit/owner |
| --- | --- | --- | --- | --- | --- |
| | | | PASS / FAIL / UNRUN | | |

- Endpoint/credential/egress guard:
- State reset/persistence and parallel isolation:
- Startup/readiness and diagnostics:
- Unsupported/divergent operations:
- What emulator evidence explicitly does not prove:

## Cost estimate

### Pricing basis

- Currency/region:
- Public on-demand or account-specific basis:
- Retrieval timestamp:
- Provider byte/time conventions:
- Tax/support/discount/credit treatment:
- Calculator/price-list snapshot or share link:

### Recurring line items

| Candidate/service | SKU/tier/region | Usage formula | Low usage | Base usage | High usage | Unit price/source/date | Base monthly subtotal |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: |
| Storage | | | | | | | |
| Requests/operations | | | | | | | |
| Query/scan/transformation | | | | | | | |
| Compute/API | | | | | | | |
| Network/transfer | | | | | | | |
| Logs/metrics/traces | | | | | | | |
| Keys/secrets/backup/support | | | | | | | |

### Totals and adjustments

| Candidate | Low monthly resources | Base monthly resources | High monthly resources | Recurring operations/labor | One-time delivery/migration | First-period total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| | | | | | | |

- Free tier/credit/commitment adjustment (separate from baseline):
- Excluded or unpriced items:
- Rounding/minimum-charge rules:
- Reconciliation with provider calculator or observed billing:

### Sensitivity and crossover

| Driver varied | Range | Cost/fit impact | Candidate crossover | Measurement/revisit trigger |
| --- | --- | --- | --- | --- |
| | | | | |

## POC and validation plan

| Question/hypothesis | Environment | Representative input/workload | Method | Predeclared pass/fail threshold | Cost/spend authority | Owner | Result/state |
| --- | --- | --- | --- | --- | --- | --- | --- |
| | | | | | | | planned / passed / failed / blocked |

### Production gaps

| Gap | Why POC/local evidence is insufficient | Production evidence/control required | Owner | Blocks what |
| --- | --- | --- | --- | --- |
| | | | | |

## Evolution, migration, and exit

- Local → CI → POC → production sequence:
- Compatibility and dual-running window:
- Data migration/backfill and validation:
- Rollback or forward repair:
- Provider/data exit path and estimated effort:
- Measurable scale, cost, reliability, security, or toil revisit triggers:

## Evidence register

| Claim/decision | Source URL or artifact location | Provider/service/version/region | Retrieved/observed | Establishes | Does not establish |
| --- | --- | --- | --- | --- | --- |
| | | | | | |

## Risks and residual risk

| Risk | Likelihood/impact boundary | Evidence | Mitigation | Residual risk | Owner/acceptance state |
| --- | --- | --- | --- | --- | --- |
| | | | | | unaccepted / accepted by named human / unknown |

## Acceptance-criteria status

| `BR/AC` or `REQ/AC` ID | Status | Evidence | Gap/owner |
| --- | --- | --- | --- |
| | satisfied / not satisfied / unverified / not applicable | | |

## Human and external-action state

- Recommendation state:
- Human decisions actually made:
- Budget/procurement approval actually made:
- External accounts/resources/tests actually created or run:
- Security/compliance/review state:
- Explicitly pending actions:

## Handoff envelope

- Receiver:
- Requested action/decision:
- Artifact ID/version, source versions, and recorded source gate state:
- Acceptance-criteria status:
- Evidence state and limits:
- Assumptions and impact if false:
- Unresolved decisions/unknowns:
- Residual risks and owners:
- Actual human/external-action state:
