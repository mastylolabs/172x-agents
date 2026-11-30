# Independent Verification, Findings, and Operational Readiness

Verification must be genuinely independent: the implementer never approves their own change. Focus effort on catching real bugs, regressions, UX friction, and operational hazards—not repeating identical unit runs or copying boilerplate.

## Risk-based QA & review method

1. **Confirm artifact identity:** Record exact commit SHA, branch, or diff inspected.
2. **Reuse valid gate digests:** If `agents resources gate-digest` matches the implementer's recorded clean pass on the exact same tree, do not wastefully recompile and rerun the entire suite; instead run targeted behavioral, boundary, negative, and UI/usability checks. Re-run the full gate only if the tree changed, no valid digest exists, or a test is suspect.
3. **Classify findings concisely:**
   - `MF` (Must Fix): Broken criterion, defect, security/data-loss risk, or contract violation. Blocks approval.
   - `NH` (Nice to Have): Evidenced improvement not required for correctness; implementer may fix or decline with a short reason.
   - `Q` (Question): Ambiguity requiring evidence or an owner product decision.
4. **Feedback cap:** Allow at most **2 review returns** before escalating to the human owner. Never weaken criteria to force a pass.

## Guarded provider review (`dev-loop` only)

- Local `APPROVED` is a recommendation, never a GitHub approval or merge.
- When `dev-loop` is opted in with configured reviewer credentials, publish via `agents github review`, approve exact head via `agents github approve`, verify live gate via `agents github gate <pr>`, and merge only via `agents github merge <pr>` (never raw `gh pr merge`, `--admin`, or `--auto`).

## Tier-3 Operational Readiness checklist (only when material)

Activate only for deployments, migrations, persistent-state changes, external dependencies, or production releases:

- **Compatibility & rollback:** Can the change roll back or forward-repair without data loss?
- **Observability & recovery:** Are failures detectable, logged without secrets, and recoverable by an operator?
- **Resource & capacity limits:** Are memory, disk, concurrency, timeout, and retry bounds enforced?
- **Ownership:** Are runbook steps and release/incident owners named?
- Mark each check `SATISFIED`, `NOT SATISFIED` (observed failure), `UNVERIFIED` (not run), or `N/A`.
