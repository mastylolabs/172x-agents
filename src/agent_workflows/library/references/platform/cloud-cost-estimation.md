# Cloud cost estimation

Use this reference for an early directional estimate or a decision-grade comparison. The result is
a transparent model, not a promised bill. Never hard-code remembered prices into a durable agent
artifact; retrieve current official rates for the selected region, service, tier, and pricing model.

## Required inputs

- Decision date, currency, provider account/region, tax treatment, and monthly time convention.
- Low/base/high or current/forecast workload values and their source.
- Requests/events by operation, payload distribution, retries, failures, peaks, and batching.
- Compute invocations/tasks, memory/vCPU, duration, concurrency, architecture, and idle behavior.
- Stored bytes by class and retention age, copies/replicas, backups, indexes, and query projections.
- Reads, queries, bytes scanned, retrieval, inter-zone/region transfer, and internet egress.
- Logs, metrics, traces, keys/secrets, networking, support, licenses, and operating labor when material.
- Free tier, credits, negotiated rates, commitments, or spot/preemptible use—kept separate from the
  undiscounted baseline unless the decision owner explicitly supplies durable eligibility.

If an input is missing, label it assumed or unknown. Use scenarios and sensitivity rather than
silently choosing an average.

## Staged method

### 1. Freeze the basis

Record:

- estimate ID/version and retrieval timestamp;
- billing region and currency;
- provider price page/calculator URL and service SKU/tier;
- decimal or binary byte convention as used by the provider;
- days/month and hours/month assumptions;
- on-demand, committed, spot, serverless, or other pricing basis;
- whether tax, support, discounts, credits, and engineering labor are included.

Do not compare one candidate after discounts with another at public on-demand rates unless that is
the named decision question.

### 2. Normalize the workload

Preserve the original inputs and calculate in explicit units.

```text
events_month = events_day × active_days_month
raw_bytes_month = events_month × mean_payload_bytes × retry_or_overhead_factor
raw_gb_month = raw_bytes_month ÷ provider_bytes_per_gb
peak_concurrency ≈ peak_requests_second × mean_duration_seconds
```

Use p95 payload/duration or a separate high scenario when averages hide billing or quota risk. If
events are batched, model both record count and billable object/request count.

### 3. Model retained storage by cohort

For simple fixed retention and stable ingestion:

```text
steady_raw_gb = raw_gb_day × retention_days × replication_or_version_factor
projection_gb = source_gb × projection_fraction × compression_ratio
backup_gb = protected_source_gb × backup_copy_factor
```

For lifecycle tiers or changing growth, model monthly cohorts separately. Include minimum storage
duration, transition, retrieval, early deletion, versioning/delete-marker, replication, metadata,
and Object Lock effects only when applicable and sourced.

### 4. Model operations and requests

Calculate each billable operation independently:

```text
objects_written_month = ceil(events_month ÷ records_per_object)
write_requests = objects_written_month × writes_per_object × retry_factor
read_requests = reads_month × objects_per_read × retry_factor
list_or_control_requests = observed_or_assumed_operation_count
operation_subtotal = billable_units × current_unit_price
```

Account for provider minimums, request-size billing increments, failed billable requests, lifecycle
transitions, and multipart operations when current pricing makes them material. Many tiny objects
can dominate request and analytical overhead despite small storage volume.

### 5. Model query and transformation

For scan-priced analytics:

```text
billable_scan_per_query = provider_round(actual_bytes_scanned)
scan_bytes_month = sum(billable_scan_per_query × query_count)
scan_tb_month = scan_bytes_month ÷ provider_bytes_per_tb
query_subtotal = scan_tb_month × current_scan_price_per_tb
```

Estimate actual scanned bytes from selected columns, partition pruning, file statistics, and
compression—not total retained bytes unless the query really scans all data. Include catalog,
result storage, transformation/compaction, crawler, failed query, and orchestration charges where
the official service model bills them.

### 6. Model functions and APIs

For request-and-duration functions:

```text
function_requests = source_events × invocation_fanout × retry_factor
gb_seconds = invocations × allocated_memory_gb × billable_duration_seconds
function_subtotal = request_units × request_rate + gb_seconds × duration_rate
```

Apply current architecture/runtime tiers, minimum duration increments, ephemeral storage,
provisioned concurrency, streaming, and asynchronous payload increments only when activated.

For an API layer:

```text
billable_api_requests = requests × provider_payload_increment(request_bytes, response_bytes)
api_subtotal = tiered_request_cost(billable_api_requests) + billable_transfer
```

Do not combine API and function request charges into one line; both may apply.

### 7. Model continuously allocated compute

For containers, VMs, or clusters:

```text
v_cpu_seconds = task_count × allocated_vcpu × running_seconds
memory_gb_seconds = task_count × allocated_memory_gb × running_seconds
compute_subtotal = v_cpu_seconds × vcpu_rate + memory_gb_seconds × memory_rate
```

Add load balancers, public IPv4, persistent disks, container registry, orchestration/control plane,
minimum instance/task count, autoscaling floor, deployment overlap, and idle environments. Compare
serverless versus continuously allocated compute at the same availability and latency level.

### 8. Model network and observability

Trace bytes across every boundary:

- ingress (often—but not always—free);
- internet egress;
- cross-zone, cross-region, NAT/proxy, CDN, private endpoint, and provider-service transfer;
- logs/metrics/traces ingestion, storage, queries, dashboards, alarms, archive, and export.

Logging the full payload can exceed primary compute cost and violate data policy. Estimate volume
from event rate and log bytes/event, then apply retention and query use.

### 9. Add one-time and operating cost

Keep resource bill and total cost of ownership visible as separate totals. Include material setup,
migration, data conversion, dual-running, load/recovery testing, support, compliance evidence,
upgrades, patching, on-call, incident response, and vendor exit. State labor rates only when supplied
or explicitly assumed; otherwise report hours/roles rather than invented currency.

### 10. Reconcile the model

For each candidate:

```text
monthly_resource_total = sum(all recurring service subtotals)
monthly_tco = monthly_resource_total + recurring_support + modeled_operating_labor
first_period_total = monthly_tco + one_time_delivery_and_migration
```

Cross-check formulas with the provider calculator when available, but retain the independent usage
table. A calculator estimate omits any usage the author did not enter.

## Cost table

| Candidate/service | SKU and region | Workload formula | Low usage | Base usage | High usage | Unit price/source/date | Base subtotal |
| --- | --- | --- | ---: | ---: | ---: | --- | ---: |
| | | | | | | | |

After the table, list:

- excluded/unpriced items and why;
- free tier/credits/commitments as a separate adjustment;
- one-time costs;
- monthly resource total and TCO total;
- rounding/minimum charge rules;
- confidence by line item, not one decorative confidence score.

## Sensitivity and crossover

Vary the two or three drivers most capable of changing the recommendation. Common drivers include
peak concurrency, function duration/memory, always-on hours, object count, scan fraction,
retention, egress, log volume, and support/operating effort.

State crossover as a measurable condition:

```text
Candidate A becomes more expensive than B near X sustained requests/second,
assuming Y duration, Z availability floor, and the cited rates.
```

Do not imply the threshold is exact when tiering, traffic shape, discounts, or labor dominate it.

## Selection rules

- Use three scenarios when uncertainty is material; one false-precision total is not useful.
- Use public on-demand rates as the neutral baseline unless current account rates are authorized and
  evidenced.
- Show free tiers and credits as temporary/eligibility-dependent adjustments, not architecture.
- Include failed/retried requests and deployment overlap when they are plausible billable work.
- Compare equivalent quality levels. A single-zone dev process is not a cost peer of a multi-zone
  production service.
- Do not round intermediate usage so aggressively that minimums or small high-volume operations
  disappear.
- Treat currency conversion and tax as separate sourced adjustments.

## Normal and failure paths

On the normal path, every subtotal traces to a workload driver and current price; scenario totals
reconcile; major exclusions are visible; and sensitivity shows when the recommendation changes.

If a price page is dynamic, ambiguous, or unavailable, preserve the formula and mark unit price
UNKNOWN rather than using memory. If account-specific discounts are unavailable, report public
baseline and the adjustment needed. If workload uncertainty spans orders of magnitude, recommend a
measurement/POC and report a range, not a midpoint as fact.

## Common mistakes

- Estimating only the headline compute or storage service.
- Mixing per-second, per-hour, per-million, GB-month, and TB-scan units.
- Omitting request fan-out, retries, query-result storage, catalog, logs, or transfer.
- Treating raw event bytes as billable analytical scan after projection/partition pruning—or the
  reverse.
- Ignoring object count and file-size effects in object storage/analytics.
- Applying a free tier twice or to an ineligible region/account/architecture.
- Comparing public serverless rates to deeply discounted reserved compute without showing both bases.
- Calling an estimate exact because a provider calculator produced it.
- Hiding operator time and migration cost inside “managed” or “self-hosted.”

## Calibration

**Good:** “At 100,000 events/day × 2 KiB × 30 days, raw monthly ingress is calculated explicitly.
The estimate separately prices object writes after batching, retained raw and compressed
projection bytes, query scans after partition pruning, conversion, API requests, function
GB-seconds, logs, and egress. Current regional prices and minimums are cited; low/high scenarios
show that scan fraction is the dominant variable.”

**Counterexample:** “S3 is pennies and Lambda is free at this scale.” It has no batching, retention,
scan, duration, region, price date, additional services, or eligibility model.

## Evidence expectations

Use official provider pricing pages, price-list APIs, calculators, and billing documentation.
Record direct URLs, retrieval date/time, region, SKU/tier, unit, and rounding. For an existing
system, reconcile against cost-and-usage data when authorized. Preserve observations and formulas;
do not quote a vendor example as if it were this workload.

For AWS, the public and in-console calculator distinction and workload-estimate limits are
documented at <https://docs.aws.amazon.com/pricing-calculator/> and
<https://docs.aws.amazon.com/cost-management/latest/userguide/pc-workload-estimate.html>. Apply the
current service-specific pricing pages named in `references/platform/aws-development-and-poc.md`.

## Escalation triggers

Escalate missing budget authority, negotiated/private pricing, currency/tax policy, commitment
purchase, unclear provider billing semantics, compliance-driven retention, unbounded egress, or a
model whose winner changes across plausible scenarios. Route required benchmark evidence to
`technical-feasibility`; keep procurement and risk acceptance with the human.

## Related assets

- `assets/platform/infrastructure-assessment-template.md` for formulas, scenarios, and totals.
- `references/platform/infrastructure-decision-method.md` for option selection.
- `references/platform/aws-development-and-poc.md` for AWS-specific service and source routing.
