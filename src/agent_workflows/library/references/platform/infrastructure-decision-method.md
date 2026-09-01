# Infrastructure decision method

Use this reference when an identified authoritative brief (`BR/AC`) or specification (`REQ/AC`) at
its recorded pre-build gate state needs an environment, hosting, data-platform, or operations
recommendation. It is a decision method, not a vendor catalog. Apply only dimensions activated by
the workload and keep local development, POC, and production conclusions separate.

## Required inputs

- Identified authoritative brief (`BR/AC`) or specification (`REQ/AC`), its recorded pre-build gate
  state, and applicable architecture/ADR versions.
- Decision owner, target environment modes, deadline, budget authority, and currency.
- Current infrastructure, contracts, data ownership, support responsibilities, and sunk constraints.
- Functional paths: write, read, query, batch, event, administration, export, and recovery.
- Workload shape: request/event rates, concurrency, payloads, retained and scanned bytes, duration,
  growth, peaks, seasonality, and region/transfer paths.
- Quality constraints: latency, availability, durability, recovery point/time, security, privacy,
  residency, retention, compliance, and auditability.
- Team skills, on-call/operations capacity, delivery horizon, portability needs, and exit constraints.
- Candidate provider/service versions and current official support/pricing evidence.

If a hard requirement or owner is missing, return the decision it blocks. If the user explicitly
wants a hypothetical early estimate, use labeled scenarios rather than refusing useful analysis.

## Readiness and operating modes

Classify each conclusion by mode; evidence does not automatically transfer between them.

| Mode | Primary objective | Acceptable evidence | Must remain explicit |
| --- | --- | --- | --- |
| Local development | Fast, deterministic developer feedback | Local execution and contract tests | Production service gaps, data safety, endpoint isolation |
| CI | Repeatable automated checks | Pinned images/tools and hermetic test results | Flake sources, external dependencies, fidelity limits |
| POC | Resolve a named product/technical/economic uncertainty | Representative bounded workload and decision threshold | Production controls, reliability, scale, migration, ownership |
| Production | Meet authoritative outcomes at their recorded gate state under owned controls | Target-region/provider evidence and operating plan | Residual risk, ongoing cost, incident/recovery ownership |

A POC stack may intentionally differ from production. Require a bridge only for artifacts whose
portability matters: contracts, data format, infrastructure definition, tests, or migration path.

Choose response depth before analysis:

- **Quick directional assessment:** compare the existing option and at most two viable
  alternatives; calculate supplied workload facts; return a preliminary choice, assumptions,
  production gaps, and measurable decision thresholds. Preserve formulas and mark unavailable
  current rates or support evidence UNKNOWN rather than delaying the useful result.
- **Decision-grade recommendation:** complete every activated comparison, cost, operating,
  migration, evidence, and review section needed to authorize the next human decision.

Do not fill a long template mechanically. Concision may remove empty or inapplicable sections, but
never evidence limits, arithmetic, assumptions, unresolved decisions, residual risks, or authority.

## Staged method

### 1. Frame the decision

State one decision sentence, owner, deadline if supplied, modes in scope, non-goals, and what action
the recommendation may enable. Separate a recommendation from procurement or permission to deploy.

### 2. Build a requirements ledger

Map each applicable `BR/AC` or `REQ/AC` ID to its source, gate state, and firmness.

| `BR/AC` or `REQ/AC` ID | Mode | Hard constraint or preference | Measure/boundary | Source/version and gate state | Status |
| --- | --- | --- | --- | --- | --- |
| | local / CI / POC / production | | | | confirmed / assumed / unknown / conflicting |

Do not translate “robust,” “cheap,” “secure,” “real time,” or “large” directly into architecture.
Ask what fails, how it is measured, and who owns the threshold.

### 3. Model the workload

Use low/base/high or current/near-term scenarios. Include write/read/query patterns, not only stored
bytes. Preserve units and formulas using `references/platform/cloud-cost-estimation.md`.

| Driver | Low | Base | High | Source or rationale | Sensitivity |
| --- | ---: | ---: | ---: | --- | --- |
| Events or requests/day | | | | | |
| Mean and p95 payload bytes | | | | | |
| Peak requests/second and duration | | | | | |
| Retention and monthly growth | | | | | |
| Queries/month and bytes scanned/query | | | | | |
| Compute memory, duration, concurrency, or vCPU-hours | | | | | |
| Ingress, inter-zone/region, and internet egress | | | | | |

### 4. Establish the smallest existing option

Describe what the current environment can satisfy without adding a new control plane, database,
queue, cluster, or vendor. Treat team familiarity and existing observability/runbooks as real
advantages, but not as permission to violate a hard constraint.

### 5. Generate only viable archetypes

Choose candidates from workload needs rather than enumerating brands:

- local process or cloud emulator for development evidence;
- managed serverless functions and event services for intermittent bounded work;
- managed application platform or container service for a continuously available process;
- virtual machines for runtime/host control where the team can operate them;
- managed relational, key-value, object, analytical, queue, or streaming services according to
  data and access semantics;
- Kubernetes only when its orchestration capabilities and operating ownership are evidenced;
- SaaS only when data, contract, exit, cost, and procurement constraints permit it.

Exclude a candidate immediately if it cannot satisfy a hard residency, contract, recovery,
security, runtime, or operating constraint.

### 6. Compare on one activated matrix

| Dimension | Required evidence | Candidate A | Candidate B | Existing option |
| --- | --- | --- | --- | --- |
| Functional/contract fit | Required operations and target-version behavior | | | |
| Delivery and local feedback | Setup, CI, debugging, iteration path | | | |
| Reliability and recovery | Failure domains, durability, RPO/RTO, restore test | | | |
| Security/privacy/compliance | Trust boundary, IAM, encryption, retention, evidence owner | | | |
| Performance/scaling | Workload boundary, bottleneck, scaling unit, quota | | | |
| Recurring resource cost | Same scenario and pricing basis | | | |
| Operating/TCO cost | On-call, upgrades, support, observability, incident burden | | | |
| Portability/exit | Contract, data export, migration time/cost | | | |
| Reversibility | Rollback or replacement path | | | |

Use pass/fail for hard constraints before weighted preferences. Do not manufacture a numeric score
when weights are not owned decisions.

### 7. Design data around semantics and access

For audit, event, or analytical pipelines, decide these before naming services:

- canonical event identity, schema/version, timestamp semantics, ordering, and idempotency;
- immutable source evidence versus derived/compacted query projections;
- integrity/tamper controls, retention, legal hold, deletion, and access separation;
- common queries, acceptable freshness, selective keys, and scan boundaries;
- small-file batching/compaction, late data, replay, backfill, schema evolution, and recovery;
- sensitive fields, minimization, tokenization/redaction, residency, and export controls.

Parquet or ORC can reduce analytical storage and scan work when queries read selected columns and
the file/partition layout matches common filters. They do not by themselves supply immutability,
transaction semantics, low-latency point lookup, access control, or an audit chain of custody.
Preserve raw evidence separately when transformation could lose or reinterpret material facts.

### 8. Separate local, POC, and production stacks

For each mode, list components, purpose, data, contracts, evidence generated, and differences from
the next mode. A local emulator should preserve application-facing API contracts where useful, but
must be paired with a target-provider integration plan for controls and behavior it cannot prove.

### 9. Calculate cost and sensitivity

Use the same scenarios and time horizon for every candidate. Include resource charges, request or
operation charges, storage/retrieval, data scan, transfer, observability, backups, keys/secrets,
networking, support, and operating labor where material. Keep free tier/credits and committed-use
discounts separate from the baseline. Identify which variable most changes the result and the
measurable crossover between options.

### 10. Recommend and stage evolution

State:

1. the selected option and why it wins under the confirmed model;
2. rejected options and the constraint/trade-off that rejected each;
3. POC tasks and predeclared success/failure thresholds;
4. production gaps and owners;
5. migration, rollback, data exit, and compatibility path;
6. triggers for revisiting the choice, such as sustained request rate, scan volume, latency,
   operating toil, compliance change, or monthly cost.

## Selection rules

- Prefer the smallest owned stack that meets hard constraints; managed does not mean zero
  operations, and self-hosted does not mean cheaper.
- Prefer scale-to-zero or request-priced compute for genuinely intermittent bounded work. Compare
  continuously allocated compute when baseline load, long execution, process control, or latency
  makes per-request/serverless behavior unsuitable.
- Add a queue or stream for an evidenced asynchronous contract, buffering/backpressure,
  independently recoverable consumer, or replay—not as a generic robustness badge.
- Use object storage for durable objects/blobs and analytical files when access semantics fit; do
  not turn it into a transactional database by accident.
- Use a relational store when integrity, transactions, relational queries, and point access are
  primary. Use an analytical projection when scan/query economics differ from the source of truth.
- Choose a region from residency, latency, service availability, recovery, and transfer evidence;
  never use a default region silently in a cost estimate.
- Prefer a pinned emulator or local dependency when it materially improves feedback and CI, but
  require a real target integration tier for provider-specific behavior.
- Keep a portable seam only where replacement is plausible and valuable. A generic abstraction
  with no second implementation or exit need adds cost without reducing lock-in.

## Normal and failure paths

On the normal path, the decision begins with authoritative `BR/AC` or `REQ/AC` outcomes at their
recorded gate state, a workload model, and the existing environment; non-viable candidates are
eliminated; remaining candidates use the same constraints and cost basis; one option is recommended
with production gaps and revisit triggers.

If workload values are absent but assumptions are authorized, return scenario-based estimates. If
they are not authorized and could reverse the decision, return UNKNOWN with the smallest
measurement request. If official support or price evidence is stale/unavailable, do not substitute
memory. If no candidate meets a hard constraint, return BLOCKED with the conflicting requirement
and decision owner rather than weakening it.

## Common mistakes

- Starting with “AWS,” “Kubernetes,” “serverless,” or a favorite database instead of a decision.
- Calling a stack robust without failure domains, detection, recovery, and owner.
- Estimating storage cost while omitting requests, scans, transfer, observability, and operations.
- Multiplying an average daily rate while ignoring peak concurrency or batching behavior.
- Treating a free tier, promotional credit, or spot price as a durable baseline.
- Comparing a POC service to a production cluster without equal requirements.
- Treating local emulation as IAM, security, durability, quota, or performance evidence.
- Choosing Parquet without query patterns, partition/compaction design, or raw-evidence semantics.
- Optimizing rare queries with excessive partitions and many tiny files.
- Claiming portability while data gravity, proprietary operations, and exit work are unmeasured.

## Calibration

**Good:** “The base scenario is 1.5 million 2 KiB events/month, 12-month retention, and 300 monthly
queries that select five columns across seven daily partitions. Compare an immutable raw object
layer plus compacted columnar projection with a managed relational option. Show storage, requests,
query scans, conversion, logs, transfer, and operator effort separately; choose only after testing
the required recovery and query path.”

**Counterexample:** “A serverless data lake is cheapest and scales forever.” The claim has no
workload, semantics, operations, failure, price, or evidence boundary.

## Evidence expectations

For each material row, cite the identified source, target version/region, retrieval date, and what
it establishes. Distinguish provider documentation from observed behavior, and observed local/POC
behavior from production evidence. Record failed checks and excluded cost. Use current official
documentation and pricing for service support and prices; community sources can identify risks but
must be verified.

## Escalation triggers

Escalate conflicting product or data policy, architecture ownership, regulatory interpretation,
procurement or commitment, budget authority, unsupported recovery/availability targets, an
irreversible migration, missing operating owner, or residual security/compliance risk to the
authorized human or specialist. Route a single factual unknown to `technical-feasibility` and a
boundary/contract decision to `principal-architect`.

## Related assets

- `assets/platform/infrastructure-assessment-template.md` for the decision artifact.
- `references/platform/cloud-cost-estimation.md` for auditable cost arithmetic.
- `references/platform/aws-development-and-poc.md` when AWS is a viable candidate.
- `references/platform/technology-decision-guide.md` for an expensive-to-reverse technology ADR.
- `assets/platform/architecture-decision-record-template.md` for the ADR.
