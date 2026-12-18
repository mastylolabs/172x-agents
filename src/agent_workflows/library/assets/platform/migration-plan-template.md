# Database migration plan: <schema or data change>

## Status

`SAFE_TO_IMPLEMENT` | `REVISE` | `BLOCKED`

State target database engine, exact version, schema revision, and deployment model. Destructive
drops or lossy changes remain `BLOCKED` until explicit human authorization and recovery contracts
are recorded.

## Target scope and environment

- Database engine and exact version:
- Schema/migration artifact identity:
- Affected tables, indexes, foreign keys, views, triggers:
- Measured or estimated row counts and write concurrency (label source):
- Deployment topology (rolling, blue/green, or maintenance window):
- Explicit coverage limits:

## Lock and mixed-version risk analysis

| Phase | Operation / DDL | Expected lock / rewrite behavior | Lock & statement timeouts | Mixed-version compatibility (`old` + `new` app) |
| --- | --- | --- | --- | --- |
| | | | | |

## Phased expand / backfill / contract plan

1. **Phase 1 — Expand (additive, backward-compatible):**
2. **Phase 2 — Backfill / Dual-write (idempotent, resumable, throttled):**
3. **Phase 3 — Verify invariants & query plans:**
4. **Phase 4 — Contract (destructive cleanup; separate release + human gate):**

## Verification and invariant checks

| Check | Exact query or command | Pass condition | Run status (`observed`, `pending`) |
| --- | --- | --- | --- |
| | | | |

## Recovery, rollback, and forward-repair

- Phase-level reversibility classification (`lossless reversible`, `forward-repair`, `destructive / PITR required`):
- Abort procedure on lock timeout or backfill failure:
- Pre-execution backup / snapshot verification owner:

## Evidence and uncertainty ledger

### Facts

- Engine version, current DDL, constraints, and authoritative requirements:

### Observations

- Directly inspected migration scripts, staging runs, row counts, or `EXPLAIN` output:

### Inferences

- Lock-duration, replication-lag, or query-plan inferences and limits:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Migration phasing, timeout, batching, and recovery decisions:

### Unknowns

- Unmeasured staging timings, production lock contention, and next resolver:

## Residual risks

- Risk, evidence, impact, and mitigation or monitoring owner:

## Handoff envelope

- Receiver and requested action:
- Artifact and version:
- Acceptance-criteria status:
- Evidence state and coverage limits:
- Assumptions:
- Unresolved decisions and owner:
- Residual risks:
- External-action state:
