---
id: dev-loop
name: Guarded Development Loop
description: Bounded brief-to-PR delivery with resource preflight, independent verification, and fail-closed GitHub merge.
version: 4
---
## Purpose
Run a bounded task-to-merged-`main` loop under explicit local opt-in: frame criteria, verify disk/worktree budgets, implement on a clean branch, prove the active gate once, obtain independent `verifier` approval, and merge only after live provider checks pass. Prompt-only coordination remains experimental and fail-closed.

## Inputs
The user task, repository instructions, active `.172x/contexts.toml` context, and local `.git/172x/config.toml` provider/merge/reviewer configuration. No pull-request number is supplied upfront.

## Participating agents
- `brief-planner`
- `engineer`
- `verifier`

## Flow
1. Validate `.172x/contexts.toml`, local `.git/172x/config.toml` reviewer credentials (`token_env`), and `agents resources check`. Dispatch one `brief-planner` (`fast` tier) to emit `assets/brief-template.md` and confirm the task fits Tier 1/2 bounded work; route Tier-3 work to `dev` or `product`.
2. Normalize the workspace: inspect branch and `git status --porcelain` (ignoring only `.172x/active-workflow` and `.172x/contexts.toml`). Stop if dirty. From updated `main`, create a descriptive branch in the current checkout (do not create worktrees in `%TEMP%`).
3. `engineer` (`standard` tier) implements the brief, runs every active gate tool using the repository's existing environment, captures `agents resources gate-digest`, commits the scoped diff, pushes, and opens a pull request targeting `main`.
4. `verifier` (`standard` tier) independently inspects the PR head, diff, and current review threads, confirms the gate digest (rerunning the full gate only if changed or unverified), exercises discriminating behavioral checks, and labels findings `MF`, `NH`, or `Q` in `assets/verification-report-template.md`.
5. On findings, `engineer` fixes every `MF`, records dispositions for `NH`, answers `Q` (or escalates product decisions to the human), reruns affected gates, and pushes. `verifier` re-checks the updated head (max **2 review-return trips**).
6. When no `MF`/`NH`/`Q` remains, `verifier` publishes via `agents github review` and approves the exact PR head via `agents github approve` using every configured reviewer's `token_env`. Never approve your own work.
7. Run `agents github gate <pr>` and `agents github merge <pr>` (never raw `gh pr merge`, `--admin`, or `--auto`). Report completion only when GitHub confirms `MERGED`.

## Parallel work
Sequential (`brief-planner` → `engineer` → `verifier` → guarded merge) because each stage consumes the exact artifact and head OID of the previous stage.

## Feedback loops
Gate failures return exact command output to `engineer`. Post-PR findings consume one of at most **2 review-return trips**; stop and escalate at the cap without weakening findings.

## Human gates
Explicit local activation and exported reviewer credentials are required before running. Stop immediately for dirty trees, Tier-3 scope, product `Q` decisions, failed resource/provider gates, or reaching the 2-return cap.

## Completion criteria
Resource preflight passed, active gate passed on the PR head, `verifier` returned `APPROVED` with zero unresolved threads, every configured reviewer approved the exact head, `agents github gate` passed, and GitHub confirmed `MERGED` into `main`.

## Failure and escalation
Never commit unknown dirty work, bypass branch protection, use `--admin` or `--auto`, or claim a queued PR is merged. Report exact branch, PR, commands, and blockers on any failure.
