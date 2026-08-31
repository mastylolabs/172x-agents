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
accepted_events_month = accepted_unique_events_day × active_days_month
accepted_payload_bytes_month = accepted_events_month × mean_accepted_payload_bytes
accepted_payload_gb_month = accepted_payload_bytes_month ÷ provider_bytes_per_gb
peak_concurrency ≈ peak_requests_second × mean_duration_seconds
```

| Variable | Units and direction |
| --- | --- |
| `accepted_events_month` | Accepted unique events/month; output of daily accepted events multiplied by active days. |
| `accepted_unique_events_day` | Accepted unique events/day; excludes rejected duplicates and failed attempts. |
| `active_days_month` | Active ingestion days/month. |
| `accepted_payload_bytes_month` | Accepted logical payload bytes/month; excludes protocol/storage overhead and rejected attempts. |
| `mean_accepted_payload_bytes` | Bytes/accepted event: accepted logical payload bytes divided by accepted unique events. |
| `accepted_payload_gb_month` | Accepted logical payload GB/month under the provider's byte convention. |
| `provider_bytes_per_gb` | Bytes/GB: provider-defined bytes divided by one billed GB; it is the divisor that converts bytes to GB. |
| `peak_concurrency` | Concurrent in-flight requests at the modeled peak; an approximate output, not requests/second. |
| `peak_requests_second` | Requests/second at the modeled peak. |
| `mean_duration_seconds` | Seconds/request across the same modeled peak interval. |

Use p95 payload/duration or a separate high scenario when averages hide billing or quota risk. If
events are batched, model both accepted record count and billable object/request attempts. Accepted
payload is logical retained input; rejected duplicates and retries do not become stored bytes merely
because their operations may be billable.

### 3. Model retained storage by cohort

For simple fixed retention and stable ingestion:

```text
steady_logical_source_gb = accepted_payload_gb_day × retention_days
steady_stored_source_gb = steady_logical_source_gb × storage_overhead_multiplier × stored_copy_multiplier
projection_gb = steady_logical_source_gb × projection_fraction × compressed_fraction
backup_gb = protected_source_gb × backup_copy_factor
```

| Variable | Units and direction |
| --- | --- |
| `steady_logical_source_gb` | Logical accepted source GB retained at steady state before storage overhead or physical copies. |
| `accepted_payload_gb_day` | Accepted logical payload GB/day: accepted unique payload bytes/day divided by `provider_bytes_per_gb`; rejected attempts are excluded. |
| `retention_days` | Days retained; it multiplies daily accepted logical GB to obtain the steady logical cohort. |
| `steady_stored_source_gb` | Physical stored source GB at steady state after overhead and copy multipliers. |
| `storage_overhead_multiplier` | Stored source bytes/accepted logical source byte; `1.05` means five percent metadata/protocol overhead and excludes rejected attempts. |
| `stored_copy_multiplier` | Physical source-copy bytes/one overhead-adjusted source byte; `2.0` means two equivalent stored copies. |
| `projection_gb` | Compressed projection GB retained at steady state. |
| `projection_fraction` | Uncompressed projection bytes/logical source byte; `0.25` means the projection contains 25% of logical source bytes. |
| `compressed_fraction` | Compressed projection bytes/uncompressed projection byte; `0.30` means the stored projection is 30% of its uncompressed size. |
| `backup_gb` | Physical backup GB retained for the modeled backup scope. |
| `protected_source_gb` | Source GB inside backup scope before backup copies, measured with the same provider byte convention; it is not total stored GB unless the complete stored source is protected. |
| `backup_copy_factor` | Retained backup bytes/protected source byte; `2.0` means two full-copy equivalents and must not include the primary source copy. |

Do not use an unlabeled “compression ratio.”

For lifecycle tiers or changing growth, model monthly cohorts separately. Include minimum storage
duration, transition, retrieval, early deletion, versioning/delete-marker, replication, metadata,
and Object Lock effects only when applicable and sourced.

### 4. Model operations and requests

Calculate each billable operation independently:

```text
planned_objects_written_month = ceil(accepted_events_month ÷ records_per_object)
attempted_write_requests = ceil(planned_objects_written_month × writes_per_object × write_attempt_multiplier)
attempted_read_requests = ceil(planned_reads_month × objects_per_read × read_attempt_multiplier)
list_or_control_requests = observed_or_assumed_operation_count
operation_subtotal = billable_units × current_unit_price
```

| Variable | Units and direction |
| --- | --- |
| `planned_objects_written_month` | Planned objects/month after batching; `ceil` rounds fractional objects upward. |
| `accepted_events_month` | Accepted unique events/month as defined in workload normalization. |
| `records_per_object` | Accepted events/object; it is the divisor that converts accepted events to planned objects. |
| `attempted_write_requests` | Attempted billable write requests/month, including applicable failed requests and retries. |
| `writes_per_object` | Planned write requests/object before failed attempts or retries. |
| `write_attempt_multiplier` | Attempted billable write requests/planned write requests; at least `1.0` and applied only to writes. |
| `attempted_read_requests` | Attempted billable object-read requests/month. |
| `planned_reads_month` | Planned logical reads/month before object fan-out or failed attempts. |
| `objects_per_read` | Planned object reads/logical read. |
| `read_attempt_multiplier` | Attempted billable object-read requests/planned object-read requests; at least `1.0` and applied only to reads. |
| `list_or_control_requests` | Billable list/control requests/month. |
| `observed_or_assumed_operation_count` | Observed or explicitly assumed billable operations/month for the named list/control operation. |
| `operation_subtotal` | Currency/month for the modeled operation class before credits or tax. |
| `billable_units` | Provider billing units/month for that operation class after minimums and rounding. |
| `current_unit_price` | Currency/billable unit for the selected region, tier, and retrieval date. |

An attempt multiplier is attempted billable operations divided by planned operations and is at
least `1.0`; it may include retries or failed billable requests. Apply it only to the operation the
provider bills. Do not feed it back into accepted records or retained bytes.

Account for provider minimums, request-size billing increments, failed billable requests, lifecycle
transitions, and multipart operations when current pricing makes them material. Many tiny objects
can dominate request and analytical overhead despite small storage volume.

### Worked arithmetic sample

This deterministic decimal-GB sample demonstrates the separation:

```text
accepted_unique_events_day = 100,000 events/day
active_days_month = 30 days/month
mean_accepted_payload_bytes = 2,048 bytes/event
retention_days = 7 days
storage_overhead_multiplier = 1.05 stored bytes/accepted byte
stored_copy_multiplier = 1.0 copies
projection_fraction = 0.25 uncompressed projection bytes/logical source byte
compressed_fraction = 0.30 compressed byte/uncompressed projection byte
records_per_object = 1,000 events/object
writes_per_object = 1 request/object
write_attempt_multiplier = 1.10 attempted/planned requests
provider_bytes_per_gb = 1,000,000,000 bytes/GB

accepted_events_month = 100,000 × 30 = 3,000,000 events
accepted_payload_bytes_month = 3,000,000 × 2,048 = 6,144,000,000 bytes
accepted_payload_gb_month = 6,144,000,000 ÷ 1,000,000,000 = 6.144 GB
steady_logical_source_gb = (100,000 × 2,048 ÷ 1,000,000,000) × 7 = 1.4336 GB
steady_stored_source_gb = 1.4336 × 1.05 × 1.0 = 1.50528 GB
projection_gb = 1.4336 × 0.25 × 0.30 = 0.10752 GB
planned_objects_written_month = ceil(3,000,000 ÷ 1,000) = 3,000 objects
attempted_write_requests = ceil(3,000 × 1 × 1.10) = 3,300 requests
```

The extra 300 attempted requests affect request usage only. They do not increase accepted events,
logical retained bytes, stored-source bytes, or projection bytes.

### 5. Model query and transformation

For scan-priced analytics:

```text
billable_scan_per_query = provider_round(actual_bytes_scanned)
scan_bytes_month = sum(billable_scan_per_query × query_count)
scan_tb_month = scan_bytes_month ÷ provider_bytes_per_tb
query_subtotal = scan_tb_month × current_scan_price_per_tb
```

| Variable or operator | Units and direction |
| --- | --- |
| `billable_scan_per_query` | Billed bytes/query after the provider's minimum and increment rules. |
| `provider_round` | Provider rule that maps actual bytes/query to billed bytes/query, rounding upward where required. |
| `actual_bytes_scanned` | Bytes/query actually read after projection, partition pruning, statistics, and compression effects. |
| `scan_bytes_month` | Billed scan bytes/month summed across query classes. |
| `query_count` | Queries/month for the corresponding `billable_scan_per_query` class. |
| `scan_tb_month` | Billed scan TB/month under the provider's byte convention. |
| `provider_bytes_per_tb` | Bytes/TB: provider-defined bytes divided by one billed TB; it is the divisor converting bytes to TB. |
| `query_subtotal` | Currency/month for scan-priced queries before credits or tax. |
| `current_scan_price_per_tb` | Currency/billed TB for the selected region, tier, and retrieval date. |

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

| Variable | Units and direction |
| --- | --- |
| `function_requests` | Attempted billable function requests/month after fan-out and retries. |
| `source_events` | Source events/month that can trigger functions. |
| `invocation_fanout` | Planned function invocations/source event before retries. |
| `retry_factor` | Attempted billable function invocations/planned function invocations; at least `1.0`, applied only to function-request usage, and never fed into accepted storage. |
| `gb_seconds` | Billable GB-seconds/month for function duration. |
| `invocations` | Billable function executions/month used for duration charging; measure separately from requests when the provider treats them differently. |
| `allocated_memory_gb` | Allocated GB/invocation. |
| `billable_duration_seconds` | Provider-rounded billable seconds/invocation. |
| `function_subtotal` | Currency/month for function request and duration charges before credits or tax. |
| `request_units` | Provider request billing units/month after its quantity increment. |
| `request_rate` | Currency/request billing unit for the selected tier and retrieval date. |
| `duration_rate` | Currency/GB-second for the selected runtime, region, and retrieval date. |

Apply current architecture/runtime tiers, minimum duration increments, ephemeral storage,
provisioned concurrency, streaming, and asynchronous payload increments only when activated.

For an API layer:

```text
billable_api_requests = requests × provider_payload_increment(request_bytes, response_bytes)
api_subtotal = tiered_request_cost(billable_api_requests) + billable_transfer
```

| Variable or operator | Units and direction |
| --- | --- |
| `billable_api_requests` | Provider request billing units/month after payload-size increments. |
| `requests` | Logical API requests/month before provider payload-size increments. |
| `provider_payload_increment` | Billed request units/logical request produced from request and response byte sizes under current provider rules. |
| `request_bytes` | Request payload bytes/logical API request. |
| `response_bytes` | Response payload bytes/logical API request. |
| `api_subtotal` | Currency/month for API request and transfer charges before credits or tax. |
| `tiered_request_cost` | Provider pricing function mapping billed request units/month to currency/month across applicable tiers. |
| `billable_transfer` | Currency/month for transfer activated by the API path; retain transfer bytes and rate as separate supporting inputs. |

Do not combine API and function request charges into one line; both may apply.

### 7. Model continuously allocated compute

For containers, VMs, or clusters:

```text
v_cpu_seconds = task_count × allocated_vcpu × running_seconds
memory_gb_seconds = task_count × allocated_memory_gb × running_seconds
compute_subtotal = v_cpu_seconds × vcpu_rate + memory_gb_seconds × memory_rate
```

| Variable | Units and direction |
| --- | --- |
| `v_cpu_seconds` | Allocated vCPU-seconds/month across modeled tasks. |
| `task_count` | Equivalent concurrently allocated tasks in the modeled interval; pair it with per-task running time on the same basis. |
| `allocated_vcpu` | Allocated vCPU/task. |
| `running_seconds` | Billed running seconds/task/month, including the modeled availability floor and idle allocation. |
| `memory_gb_seconds` | Allocated memory GB-seconds/month across modeled tasks. |
| `allocated_memory_gb` | Allocated memory GB/task. |
| `compute_subtotal` | Currency/month for vCPU and memory allocation before other services, credits, or tax. |
| `vcpu_rate` | Currency/vCPU-second for the selected region and commitment basis. |
| `memory_rate` | Currency/GB-second for the selected region and commitment basis. |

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

| Variable | Units and direction |
| --- | --- |
| `monthly_resource_total` | Currency/month: sum of all recurring provider-service subtotals before support, operating labor, credits, and tax unless explicitly stated otherwise. |
| `monthly_tco` | Currency/month: resource total plus recurring support and modeled operating labor on the same basis. |
| `recurring_support` | Currency/month for provider or third-party support included in the decision. |
| `modeled_operating_labor` | Currency/month for supplied or explicitly assumed operating labor; otherwise report hours/roles outside this sum. |
| `first_period_total` | Currency for the named first period: one `monthly_tco` period plus one-time delivery and migration. |
| `one_time_delivery_and_migration` | Currency/first period for non-recurring setup, delivery, migration, conversion, and dual-running work included by the model. |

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
