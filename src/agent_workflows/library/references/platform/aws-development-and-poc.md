# AWS development and POC guidance

Use this reference only when AWS remains a viable candidate after the provider-neutral comparison.
It is a selection and evidence guide, not a default AWS architecture. Re-check every service,
limit, operation, price, and local-emulator claim against current primary sources at decision time.

## Required inputs

- Identified authoritative brief (`BR/AC`) or specification (`REQ/AC`), its recorded pre-build gate
  state, and stable system/data ownership, trust boundaries, and normal/failure contracts.
- Local development, CI, POC, and production modes in scope.
- Workload and cost scenarios from `references/platform/cloud-cost-estimation.md`.
- AWS region, account boundary, residency, retention, recovery, and security constraints.
- Required service API operations, integrations, infrastructure resources, runtimes, and versions.
- Query patterns, freshness, event ordering/idempotency, file-size/partition strategy, and data exit.
- Team ability to operate AWS IAM, observability, incident response, deployment, and cost controls.

## Readiness

Do not select AWS services from a feature list before the workload and contracts are stable. A
local AWS-shaped emulator can accelerate development before an AWS account exists, but it cannot
decide whether AWS production controls, pricing, quotas, or operating burden fit the outcome.

## Staged method

### 1. Map needs to service classes

Map each need before naming a product:

| Need | Required semantics | Candidate class | Evidence needed |
| --- | --- | --- | --- |
| Ingress/API | auth, validation, payload, latency, throttling, errors | managed API or owned service | exact integration and limit docs |
| Processing | duration, state, concurrency, retries, runtime control | function, container, batch, stream | target runtime and failure observation |
| Buffering | acknowledgement, ordering, backpressure, replay, DLQ | queue or stream | delivery semantics and recovery test |
| Evidence storage | immutability, retention, durability, access | versioned/object or transactional store | data policy and target controls |
| Analytical projection | selected columns, partitions, freshness | columnar object data or warehouse | representative scan/query evidence |
| Catalog/query | schema evolution, discovery, concurrency | catalog plus serverless/managed query | exact format and query support |

### 2. Evaluate object storage and retention

Amazon S3 is a candidate for durable object and analytical-file storage. Price storage class,
requests, lifecycle transitions, retrieval, replication, management features, and transfer—not
only GB-month. Choose keys, object size, batching, versioning, lifecycle, and replication from
access and recovery behavior.

If the requirement is write-once-read-many protection, evaluate S3 Object Lock with versioning,
retention mode, legal hold, permissions, and operational recovery against the exact policy. Object
Lock can help protect object versions from overwrite/deletion; it does not establish the complete
audit/compliance system or validate legal interpretation. Use the official guide:
<https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html>.

### 3. Separate raw evidence from analytical projection

For audit/event pipelines, a useful candidate pattern is:

```text
authenticated producer
  → validated ingress
  → durable acknowledgement/buffer when required
  → immutable raw event objects or records
  → owned batch/stream conversion and compaction
  → partitioned compressed Parquet analytical projection
  → catalog/workgroup
  → Athena queries or downstream export
```

This is not a prescription. Define canonical event ID/schema, idempotency, late/replayed events,
ordering, tamper/integrity controls, retention, and access separation first. Do not write one tiny
S3 object per event without pricing requests and query/file overhead. Do not discard raw evidence
unless the approved data policy says the transformed representation is authoritative.

Athena benefits when Parquet/ORC column selection, compression, file statistics, and partitions
reduce bytes read. Partition by common bounded filters such as event date and, only when useful,
source/tenant; avoid sparse/high-cardinality layouts and many tiny files. Validate representative
queries with actual scan bytes. Current official guidance:

- <https://docs.aws.amazon.com/athena/latest/ug/performance-tuning-data-optimization-techniques.html>
- <https://docs.aws.amazon.com/athena/latest/ug/columnar-storage.html>
- <https://docs.aws.amazon.com/athena/latest/ug/partitions.html>

### 4. Choose transformation and ingestion deliberately

Compare only options that implement the required acknowledgement and recovery contract:

- direct API/function-to-object writes for simple bounded flows where object size, retry,
  idempotency, and failure behavior are acceptable;
- a queue between acknowledgement and persistence for buffering/backpressure and independently
  recoverable consumers;
- Amazon Data Firehose when its current delivery, buffering, conversion, retry, and destination
  behavior fits;
- Lambda for short, event-driven transformations within current limits;
- an ECS/Fargate task or another owned service for sustained, long-running, streaming, specialized
  runtime, or process-control needs;
- Glue/Athena CTAS or an owned batch job for compaction and format conversion when their latency,
  cost, and recovery behavior fit.

Price every invoked service and the failure/retry path. Do not add SQS, Firehose, Glue, or a stream
solely because a diagram should look robust.

### 5. Choose API and compute as separate decisions

API Gateway plus Lambda can fit intermittent, bounded, stateless request paths. Model API request
and transfer charges separately from Lambda requests, memory-duration, concurrency, logs, and any
networking. Verify current payload, timeout, authorizer, streaming, and integration behavior.

FastAPI is an application framework, not a hosting model. It can run in a container/service or be
adapted to a function event model. Compare:

- API Gateway + Lambda for low/bursty demand and minimal idle allocation;
- FastAPI in an owned managed container/service for process control, portable ASGI behavior,
  continuous load, longer work, streaming, or predictable warm capacity;
- a simpler provider-managed endpoint when it meets the actual contract.

Include deployment, health, scaling floor, load balancing, patching, observability, and on-call
ownership for a service. Use the current AWS Lambda/Fargate decision guide as one input, not as the
decision: <https://docs.aws.amazon.com/decision-guides/latest/fargate-or-lambda/fargate-or-lambda.html>.

### 6. Evaluate local development and CI candidates

When local AWS API-contract feedback would materially accelerate development or CI, compare the
smallest viable candidates on the required service operations, integration behavior, isolation,
startup/reset needs, reproducibility, diagnostics, license, maintenance evidence, and real-AWS
bridge. Candidates may include an application-seam fake, an emulator, or an authorized sandbox;
do not require every lane. Floci is one possible emulator candidate. Its official repository
describes a free, open-source local AWS emulator that accepts standard AWS SDK, CLI, Terraform,
CDK, and OpenTofu workflows through a local endpoint. If evidence selects it for comparison, start
from <https://github.com/floci-io/floci> and inspect the current README, license,
service/operation documentation, releases, changelog, and relevant open issues.

Recommend Floci for local/CI or a bounded POC only when all of these hold:

1. The selected release supports every required service and exact API operation/integration.
2. The application can inject an explicit endpoint (commonly the documented local port 4566) and
   use unmistakably dummy credentials.
3. The environment prevents accidental calls to real AWS—for example explicit endpoint assertions,
   no production credentials, and network/account guardrails appropriate to the test runner.
4. The image/tool version is pinned (and digest when reproducibility requires it); `latest` is used
   only for disposable exploration.
5. State reset/persistence, startup readiness, parallel-test isolation, and failure diagnostics are
   defined.
6. A separate AWS sandbox integration tier covers every provider-specific control or behavior that
   matters to the decision.

Use a fidelity matrix rather than “works locally”:

| Required path | Exact Floci version/operation evidence | Local test | Real-AWS test still required | Limit/owner |
| --- | --- | --- | --- | --- |
| S3 write/read/version/retention operation | | | yes/no and why | |
| Lambda runtime/event source/retry | | | | |
| API Gateway route/auth/error mapping | | | | |
| Glue catalog/partition operation | | | | |
| Athena DDL/query/result path | | | | |
| IAM/KMS/policy denial path | | | | |

Floci can be an excellent dev/POC stack when this matrix passes. It is not evidence for AWS
durability, IAM/KMS enforcement, Object Lock compliance, quotas, throttling, latency, regional
failure, autoscaling, managed-service operations, or billing. Test those in an isolated real-AWS
environment with explicit spend and mutation authority.

### 7. Build the cost model

At minimum, evaluate the activated lines below with current regional pricing:

| Service/class | Usage drivers and often-missed additions |
| --- | --- |
| S3 | GB-month by class, PUT/GET/LIST, transitions, retrieval, versioning, replication, transfer |
| Athena | billable bytes scanned and rounding/minimums, result S3, Glue catalog, failed queries |
| Lambda | requests, memory-duration, architecture/tier, retries, provisioned capacity/storage if used |
| API Gateway | API type/tier, billable requests or payload increments, authorizer/integration, transfer |
| Firehose/Glue | ingested/processed bytes, conversion, compute, catalog/crawler, destination services |
| Queue/stream | requests or records/payload units, retention, fan-out, encryption/transfer |
| Fargate/service | vCPU, memory, runtime floor, storage, load balancer, registry, public IP/network |
| CloudWatch | log/metric/trace ingestion, storage, query, dashboards, alarms, archive/export |
| Shared controls | KMS/secrets, Config/CloudTrail if activated, backup, NAT/private endpoints, support |

Use `references/platform/cloud-cost-estimation.md`; never infer a low bill from “serverless.”

### 8. Define POC evidence and production bridge

Predeclare what the POC decides. A useful progression may be:

1. pure unit/domain tests with no cloud dependency;
2. Floci-backed local/CI contract and integration tests for covered operations;
3. isolated AWS sandbox smoke tests for IAM, encryption, event wiring, limits, and infrastructure;
4. representative data/query/load/recovery test in the chosen region;
5. production readiness review, budget decision, and owned rollout.

Record infrastructure definitions, endpoint configuration, test data, data-format/schema contracts,
and migration steps that cross stages. Do not promote emulator state or POC data as production.

## Selection rules

- Recommend S3 + Parquet + Athena when immutable/object storage and analytical scan patterns fit,
  not for transactional update or consistently low-latency point-query requirements.
- Require partition and compaction strategy before claiming Athena cost savings.
- Use Object Lock only for an approved immutability/retention requirement with permission and
  recovery design; do not add it as decorative security.
- Prefer Lambda for bounded bursty work; prefer a service/container when runtime and workload
  semantics demand it. Quantify the crossover.
- Prefer API Gateway HTTP/REST type from required features and current pricing, not habit.
- Evaluate Floci only when the provider-neutral local/CI comparison selects it as a viable
  candidate, and recommend it only after exact-operation and isolation checks pass.
- Keep a real-AWS integration tier whenever production depends on AWS-specific controls or behavior.

## Normal and failure paths

On the normal path, the AWS option survives the provider-neutral constraint matrix, each service
has a contract and cost driver, the selected local/CI candidate is assessed against exact required
operations, and the POC has a real-AWS bridge plus production gaps and owners.

If required Floci operations are unsupported or behavior diverges, keep unaffected local tests and
move the missing path to an authorized sandbox, a narrower fake at the application seam, or another
evaluated emulator—do not weaken the test. If AWS pricing/support evidence cannot be retrieved,
preserve formulas and return unknown unit rates. If Object Lock, IAM, recovery, or residency policy
is undecided, block that production conclusion.

## Common mistakes

- Treating AWS as selected because the user used AWS services as examples.
- Writing every audit event as a tiny Parquet or S3 object.
- Replacing canonical raw evidence with a lossy query projection.
- Ignoring S3 requests, Athena scan minimums/results, Glue, logs, egress, or NAT/network charges.
- Calling Lambda “free” or Fargate “expensive” without the same workload and availability model.
- Treating FastAPI as an alternative to API Gateway rather than separating framework and hosting.
- Using production credentials or an implicit endpoint in local-emulator tests.
- Pinning no Floci version, assuming every advertised service implements every operation, or
  treating emulator success as AWS proof.
- Using a POC to certify compliance, durability, security, recovery, or production cost.

## Calibration

**Good:** “If the provider-neutral comparison selects Floci, use it in local/CI only after its pinned
release passes the required S3 write/version, Lambda invocation, API Gateway route, Glue
table/partition, and Athena query operations. Keep dummy
credentials and assert the local endpoint. Store canonical audit evidence separately from compacted
Parquet query files. Run IAM/KMS/Object Lock and representative scan-cost tests in an isolated AWS
sandbox before selecting production.”

**Counterexample:** “Floci supports AWS, so the exact stack is production-compatible and free to
test; deploy the same containers to AWS.” This conflates API emulation, deployment, operations,
security, billing, and production evidence.

## Evidence expectations

Use current official primary sources and record retrieval date, selected region, service/version,
and applicability:

- Floci repository and release evidence: <https://github.com/floci-io/floci> and
  <https://github.com/floci-io/floci/releases>
- S3 pricing: <https://aws.amazon.com/s3/pricing/>
- Athena pricing: <https://aws.amazon.com/athena/pricing/>
- Lambda pricing: <https://aws.amazon.com/lambda/pricing/>
- API Gateway pricing: <https://aws.amazon.com/api-gateway/pricing/>
- Fargate pricing: <https://aws.amazon.com/fargate/pricing/>
- Data Firehose pricing: <https://aws.amazon.com/firehose/pricing/>
- Glue pricing: <https://aws.amazon.com/glue/pricing/>
- CloudWatch pricing: <https://aws.amazon.com/cloudwatch/pricing/>
- AWS Pricing Calculator: <https://docs.aws.amazon.com/pricing-calculator/>
- AWS Cost Optimization Pillar:
  <https://docs.aws.amazon.com/wellarchitected/latest/cost-optimization-pillar/welcome.html>

The linked pages can change. Do not copy their current rates into this reference. Preserve direct
source URLs and calculation snapshots in the assessment.

## Escalation triggers

Escalate design-time IAM and security architecture to `threat-modeling-specialist`, current
implemented-artifact security review to `security-reviewer`, system/data boundary changes to
`principal-architect`, unsupported or materially divergent operations to `technical-feasibility`,
and budget/procurement/compliance acceptance to the human. Require explicit external authority
before creating an AWS account/resource, running billable tests, changing cloud configuration, or
using credentials.

## Related assets

- `assets/platform/infrastructure-assessment-template.md` for the stack and fidelity proposal.
- `references/platform/infrastructure-decision-method.md` for provider-neutral selection.
- `references/platform/cloud-cost-estimation.md` for workload and price arithmetic.
- `assets/security/threat-control-contract-template.md` when the selected design activates a
  preimplementation threat/control contract.
