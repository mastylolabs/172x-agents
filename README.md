# 172X Agents

[![CI](https://github.com/mastylolabs/172x-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/mastylolabs/172x-agents/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.md)
[![Hosts](https://img.shields.io/badge/hosts-Codex%20%7C%20Antigravity%20%7C%20Claude%20Code%20%7C%20Gemini%20CLI%20%7C%20Cursor-12564a.svg)](docs/HOST_INTEGRATIONS.md)
[![Catalog](https://img.shields.io/badge/catalog-forge.172x.ai-1f2937.svg)](https://forge.172x.ai/)

Lightweight, platform-agnostic AI-agent workflows for **OpenAI Codex**, **Google Antigravity**, **Claude Code**, **Gemini CLI**, and **Cursor**.

172X Agents ships **10 focused capability roles** (each `<= 2.5 KB` core), **4 risk-tiered workflows**, **model/reasoning tiering**, **hard context-budget enforcement**, and **deterministic resource/gate checks** in a sub-65 KB Markdown library—with zero bespoke agent runtime, database, or daemon.

## 30-second Quick Start

Install the latest standalone CLI (no Python required; see [distribution contract](docs/DISTRIBUTION.md)), or install from source with `uv`:

```bash
curl -fsSL https://forge.172x.ai/install.sh | sh
# Windows PowerShell: irm https://forge.172x.ai/install.ps1 | iex
```

Install skills globally for your host (or export a workspace-portable bundle):

```bash
agents install codex        # ~/.codex/skills/172x-*
agents install antigravity  # ~/.gemini/config/skills/172x-*
agents install claude       # ~/.claude/skills/172x-* + native ~/.claude/agents/172x-*.md
agents install gemini       # ~/.gemini/skills/172x-*
agents install cursor       # ~/.cursor/skills/172x-*
agents install portable     # ./.agents/skills/172x-* (cross-host workspace bundle)
```

Install only what you need with `--only`, or inspect any role's exact contract and byte budget before installing:

```bash
agents show root-cause-debugger
agents install antigravity --only fast
agents install codex --only dev
agents install claude --only system-architect --only security-specialist
agents install cursor --only root-cause-debugger --only database-migration-specialist
```

Remove managed skills safely at any time with `agents uninstall <host> [--only ID] [--dry-run]`.

## Risk-tiered workflows

| Workflow | Tier | Participating Roles | Use When |
| :--- | :--- | :--- | :--- |
| `fast` | Tier 1 | `engineer`, `verifier` | Bugfixes, UI polish, docs, small refactors |
| `dev` | Tier 2 | `brief-planner`, `product-designer`, `engineer`, `verifier` (+ conditional Tier-3) | Standard vertical slices with UX craft & owner walkthrough |
| `dev-loop` | Guarded PR | `brief-planner`, `engineer`, `verifier` | Opt-in branch-to-PR loop with fail-closed `agents github` merge guard |
| `product` | Tier 3 | Core delivery roles (with explicit Design, Build, Usability & Release owner gates) | New products, major architecture, auth/money/migrations, production releases |

## 10 capability roles & model tiers

| Domain | Role | `model_tier` | Responsibility |
| :--- | :--- | :--- | :--- |
| Product | `brief-planner` | `fast` | Scope, non-goals, `AC-*` criteria, Tier 1/2/3 risk classification |
| Design | `product-designer` | `standard` | Visual hierarchy, UX craft, reachable states, interactive owner walkthrough |
| Platform | `system-architect` | `deep` | System boundaries, typed contracts, ADRs, feasibility, conditional infra/cost |
| Platform | `engineer` | `standard` | Bounded vertical slices, focused tests, resource hygiene, runnable builds |
| Platform | `database-migration-specialist` | `deep` | Zero-downtime expand/contract migrations, lock/backfill bounds, reversibility |
| Quality | `verifier` | `standard` | Independent QA + code/UX review, gate-digest reuse, `MF`/`NH`/`Q` findings |
| Quality | `root-cause-debugger` | `standard` | Minimal reproduction & falsifiable hypothesis elimination before code edits |
| Quality | `codebase-auditor` | `deep` | Pre-build design/architecture readiness & read-only codebase/efficiency audits |
| Quality | `operations-reviewer` | `standard` | Tier-3 deployment, migration, rollback, observability & resource readiness |
| Security | `security-specialist` | `deep` | Tier-3 pre-build `CTRL-*` threat contracts & post-build security reviews |

## Why 172X Agents? (Anti-bloat by construction)

- **Hard byte ceilings enforced in CI (`agents validate`):** every specialist core `<= 2.5 KB`, total support closure `<= 12 KB`, entire operational library `<= 100 KB`.
- **Zero runtime bloat:** no agent server, database, scheduler, daemon, bundled MCP server, or model API wrapper.
- **Independent verification:** implementation roles cannot approve their own work; verifiers reuse clean `gate-digest` hashes on unchanged trees instead of wasting minutes recompiling.
- **Zero repo pollution:** global user-home skills; optional project activation writes only Git-ignored `.172x/` + `.git/info/exclude`.

## Deterministic resource budgets & gate-digest reuse

Prevent disk amplification (e.g. runaway Rust `target/` and `%TEMP%` worktrees) and redundant full-suite reruns:

```bash
agents resources check                              # Verify >= 50 GB free, <= 2 worktrees, <= 25 GB local target
agents resources env --language rust --shell powershell
agents resources gate-digest                        # Tree + gate command SHA-256 for verifier reuse
```

## Local activation, validation & diagnostics

Supported languages: **Python**, **Rust**, **TypeScript**, and **Go** across **macOS**, **Windows**, and **Linux**.

```bash
agents activate typescript --host cursor
agents activate rust --host antigravity
agents doctor
agents validate
agents list --host claude
agents capabilities
```

## Documentation

- [Getting started](docs/getting-started.md)
- [Agent catalog](docs/agents.md)
- [Architecture](docs/ARCHITECTURE.md)
- [CLI contract](docs/CLI.md)
- [Host integrations](docs/HOST_INTEGRATIONS.md)
- [Codex integration](docs/CODEX_INTEGRATION.md)
- [Distribution](docs/DISTRIBUTION.md)
- [Experimental status](docs/DEV_LOOP_VALIDATION.md)

## License & governance

MIT License ([LICENSE.md](LICENSE.md)). See [CONTRIBUTING.md](CONTRIBUTING.md), [SUPPORT.md](SUPPORT.md), [CHANGELOG.md](CHANGELOG.md), [SECURITY.md](SECURITY.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), [TRADEMARKS.md](TRADEMARKS.md), and [RELEASING.md](RELEASING.md).
