# Database migrations

Use this reference when designing or reviewing persistent schema changes, index builds, data
backfills, or constraint updates where downtime, table locks, mixed-version compatibility, or data
loss are material concerns. Apply it proportionately: a new empty table needs clean forward/down
hygiene; a high-write production table requires strict expand/contract phasing.

## Required inputs

- Exact database engine and major/minor version (for example: PostgreSQL 16.4, MySQL 8.0, SQLite 3.45).
- Current table DDL, indexes, foreign keys, views, triggers, and dependent query paths.
- Proposed target schema, data invariants, and retention/compliance requirements.
- Table size, row count, peak read/write concurrency, and deployment model (rolling vs. offline).
- Backup, point-in-time recovery, and rollback expectations.

Missing engine version or current schema blocks lock-safety claims. Missing table volume permits
drafting a conservative phased plan only when unmeasured timings remain explicitly labeled unknown.

## Staged method

1. **Inventory blast radius.** Identify every table, index, foreign key, trigger, view, and active
   application version touching the target columns or constraints.
2. **Classify lock and rewrite risk.** Determine whether each DDL statement acquires metadata-only
   locks, blocks concurrent writes, blocks concurrent reads, or forces a full table rewrite on the
   exact target engine version.
3. **Design expand/contract phases.** Separate additive schema expansion, dual-write/backfill,
   read-path cutover, constraint validation, and final destructive contraction across independent
   deployments so rollback of application code never crashes against missing columns.
4. **Bound locks and backfill load.** Require explicit `lock_timeout` and `statement_timeout`
   guards, retry-safe migration wrappers, concurrent/online index builds where supported, and
   idempotent keyset-paginated backfill batches with pacing controls.
5. **Define invariant and query-plan checks.** Specify SQL invariant queries (zero nulls, zero
   duplicates, row-count reconciliation) and representative `EXPLAIN` checks before cutover.
6. **Verify recovery per phase.** Classify each phase as lossless reversible, forward-repair only,
   or destructive (requiring explicit human signoff and verified snapshot/PITR readiness).

## Expand/contract risk matrix

| Change class | Unsafe single-step hazard | Safe staged pattern |
| --- | --- | --- |
| Rename column or table | Breaks running old app instances immediately | Add new column → dual-write + backfill → switch reads → drop old column in later release |
| Add `NOT NULL` on existing table | Full table scan under exclusive lock | Add nullable → backfill → add `NOT VALID` check constraint → `VALIDATE CONSTRAINT` |
| Add index on large active table | Blocks writes (or reads) for minutes/hours | Build index concurrently/online outside multi-statement transaction; verify valid state |
| Change column type / narrowing | Table rewrite + silent truncation or cast failure | Add target-type column → dual-write + validate cast → cut over → contract later |
| Drop column / table / constraint | Irreversible data loss if deploy rolls back | Stop all reads/writes first → soak period → backup/snapshot verification → explicit human drop gate |

## Normal and failure paths

On the normal path, every migration phase is backward-compatible with the immediately preceding
application version, bounded by lock timeouts, verified on representative staging data with exact
invariant checks, and paired with clear abort/recovery instructions.

On a failure path (lock timeout exceeded, invalid concurrent index, partial backfill error, or
invariant mismatch), abort cleanly without leaving a half-applied blocking transaction, record the
exact failing phase and invariant state, and apply the documented phase-specific recovery step
(such as dropping an invalid index before retry or pausing backfill throttling). Never retry a
destructive drop blindly.

## Common mistakes

- Running `CREATE INDEX` without `CONCURRENTLY` (or engine online equivalent) on hot tables.
- Combining column addition, backfill, application cutover, and old-column drop in one release.
- Omitting `lock_timeout`, allowing a queued `ALTER TABLE` to pile up every subsequent query behind it.
- Backfilling millions of rows in one giant transaction, causing replication lag or WAL/undo bloat.
- Claiming a `down` migration is a safe rollback when dropping a column or transforming values is lossy.
- Testing migrations only on an empty schema instead of representative legacy rows and mixed versions.

## Calibration

**Good:** “Phase 1 adds nullable `billing_region` (`lock_timeout=2s`) and builds
`idx_orders_region_created` with `CREATE INDEX CONCURRENTLY`. Phase 2 backfills in 5,000-row
keyset batches with 100ms sleep and verifies `COUNT(*) WHERE billing_region IS NULL = 0`. Phase 3
validates `NOT NULL` via `NOT VALID` + `VALIDATE CONSTRAINT`. Phase 4 drops legacy `region_code`
only after `v4.2` soak and explicit human signoff.”

**Counterexample:** “Write one Alembic migration to rename `region_code` to `billing_region` and
set `NOT NULL`; downgrade renames it back.”

## Evidence expectations

Cite exact engine version, inspected DDL, lock/rewrite rules, staging fixture row counts, exact
verification queries, and observed `EXPLAIN` or staging timing output. Keep unmeasured production
timings and traffic estimates explicitly labeled as unknowns or assumptions.

## Escalation triggers

- Destructive column/table drops, lossy type narrowing, or maintenance-window downtime require
  explicit human risk approval.
- Cross-service data ownership or datastore engine changes route to `principal-architect` or
  `principal-infrastructure-architect`.
- Tenant-isolation keys, encryption-at-rest changes, or PII retention migrations route to
  `security-reviewer` or `threat-modeling-specialist`.
- Production release sequencing, backup/PITR verification, and alerting thresholds route to
  `operational-readiness-reviewer`.

## Related assets

- `assets/platform/migration-plan-template.md`
- `references/common/evidence-and-uncertainty.md`
- `references/common/handoff-envelope.md`
