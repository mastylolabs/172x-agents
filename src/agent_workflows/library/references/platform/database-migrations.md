# Database Migrations Reference

Apply this reference for persistent schema evolutions, index builds, data backfills, and constraint changes on active databases.

## Expand/contract risk matrix

| Change class | Single-step hazard | Safe staged pattern |
| :--- | :--- | :--- |
| Rename column/table | Breaks running old app instances | Add new → dual-write + backfill → switch reads → contract drop later |
| Add `NOT NULL` | Full table scan under exclusive lock | Add nullable → backfill → `CHECK (... IS NOT NULL) NOT VALID` → `VALIDATE CONSTRAINT` |
| Add index on hot table | Blocks concurrent writes/reads | Build `CONCURRENTLY`/online outside multi-statement txn; verify valid index |
| Narrow/change type | Table rewrite + silent truncation | Add target column → dual-write + cast audit → cut over → contract later |
| Drop column/table | Irreversible data loss on app rollback | Stop all reads/writes → soak → verify snapshot/PITR → explicit human drop gate |

## Lock, backfill, and verification bounds

- Always bound DDL with explicit `lock_timeout` and `statement_timeout` so queued `ALTER TABLE` statements cannot stall live traffic.
- Run backfills in idempotent, resumable keyset-paginated batches with pacing to avoid replication lag and WAL/undo bloat.
- Require SQL invariant queries (zero nulls, zero duplicates, row-count reconciliation) and staging `EXPLAIN` evidence before cutover.
- Classify every phase honestly: `lossless reversible`, `forward-repair`, or `destructive (PITR/backup required)`. Never claim a lossy `down` migration is a safe rollback.

## Escalation triggers

- Destructive drops, lossy narrowing, or offline windows → explicit human risk approval.
- Cross-service data ownership or engine swaps → `system-architect`.
- PII retention, encryption, or tenant-isolation keys → `security-specialist`.
- Production backup/PITR verification and rollout alerting → `operations-reviewer`.
