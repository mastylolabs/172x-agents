# Resource, Build-Cache, and Workspace Policy

Prevent disk amplification, orphaned worktrees, and redundant full-suite rebuilds. Run `agents resources check` before creating worktrees or running heavy native builds.

## Hard resource budgets

| Resource | Hard Limit | Enforcement |
| :--- | :--- | :--- |
| Free disk space on build volume | >= 50 GB | Block new worktrees or builds below ceiling |
| Active Git worktrees per repo | <= 2 (0 prunable) | Never create worktrees in `%TEMP%` or `/tmp`; use one dedicated sibling root and run `git worktree remove` + `git worktree prune` on completion |
| Product build + temp footprint | <= 25 GB | Share one `CARGO_TARGET_DIR` (and `sccache` when installed); never duplicate `.cargo-home/` per product |
| Retained rollback executables | <= 2 (`current` + `previous`) | Rotate/overwrite older previews instead of accumulating wave archives |
| Leaked test temp directories | 0 after test run | Use RAII temp dirs (`tempfile::TempDir` / `tmp_path`) under a short path; clean scratch on exit |
| Non-code delivery artifacts vs source | <= 0.5x source bytes | Use Git commits/tags + tiny SHA-256 manifests; never serialize full source trees into JSON archives |

## Rust build hygiene

Use `agents resources env --language rust` to configure shared, low-footprint builds:

- Share one `CARGO_TARGET_DIR` across worktrees (or enable `RUSTC_WRAPPER=sccache`).
- Set `CARGO_PROFILE_DEV_DEBUG=line-tables-only` (or `0` when PDBs are unnecessary on Windows) to cut debug artifact size by 60–80%.
- Keep `CARGO_INCREMENTAL=0` in automated verification runs to avoid unbounded incremental caches.

## Gate-digest reuse

Avoid running identical full test/lint suites twice on unchanged code:

1. After a clean gate pass, compute the tree fingerprint with `agents resources gate-digest`.
2. Record the digest, exact commands, and commit/tree SHA in the implementation handoff.
3. Independent verifiers confirm the digest matches the current tree, then focus execution on discriminating behavioral, negative, UI, and regression checks instead of redundantly recompiling the entire workspace.
