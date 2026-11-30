# 172X Agents

Lightweight, platform-agnostic AI-agent workflows for **OpenAI Codex**, **Google Antigravity**, **Claude Code**, and **Gemini CLI**.

172X Agents ships **8 focused capability roles**, **4 risk-tiered workflows**, **model/reasoning tiering**, and **deterministic resource/gate checks** in a sub-60 KB Markdown library—with zero bespoke agent runtime, database, or daemon.

## Install

Install the standalone CLI (see [distribution contract](docs/DISTRIBUTION.md)), or install from source with `uv`:

```bash
agents install codex        # ~/.codex/skills/172x-*
agents install antigravity  # ~/.gemini/config/skills/172x-*
agents install claude       # ~/.claude/skills/172x-* + native ~/.claude/agents/172x-*.md
agents install gemini       # ~/.gemini/skills/172x-*
agents install portable     # ./.agents/skills/172x-* (cross-host workspace bundle)
```

Install only what you need with `--only`:

```bash
agents install antigravity --only fast
agents install codex --only dev
agents install claude --only system-architect --only security-specialist
```

Remove managed skills safely with `agents uninstall <host> [--only ID] [--dry-run]`.

## Risk-tiered workflows

| Workflow | Tier | Participating Roles | Use When |
| :--- | :--- | :--- | :--- |
| `fast` | Tier 1 | `engineer`, `verifier` | Bugfixes, UI polish, docs, small refactors |
| `dev` | Tier 2 | `brief-planner`, `product-designer`, `engineer`, `verifier` (+ conditional Tier-3) | Standard vertical slices with UX craft & owner walkthrough |
| `dev-loop` | Guarded PR | `brief-planner`, `engineer`, `verifier` | Opt-in branch-to-PR loop with fail-closed `agents github` merge guard |
| `product` | Tier 3 | All 8 roles (with explicit Design, Build, Usability & Release owner gates) | New products, major architecture, auth/money/migrations, production releases |

## 8 capability roles & model tiers

| Domain | Role | `model_tier` | Responsibility |
| :--- | :--- | :--- | :--- |
| Product | `brief-planner` | `fast` | Scope, non-goals, `AC-*` criteria, Tier 1/2/3 risk classification |
| Design | `product-designer` | `standard` | Visual hierarchy, UX craft, reachable states, interactive owner walkthrough |
| Platform | `system-architect` | `deep` | System boundaries, typed contracts, ADRs, feasibility, conditional infra/cost |
| Platform | `engineer` | `standard` | Bounded vertical slices, focused tests, resource hygiene, runnable builds |
| Quality | `verifier` | `standard` | Independent QA + code/UX review, gate-digest reuse, `MF`/`NH`/`Q` findings |
| Quality | `codebase-auditor` | `deep` | Pre-build design/architecture readiness & read-only codebase/efficiency audits |
| Quality | `operations-reviewer` | `standard` | Tier-3 deployment, migration, rollback, observability & resource readiness |
| Security | `security-specialist` | `deep` | Tier-3 pre-build `CTRL-*` threat contracts & post-build security reviews |

## Deterministic resource budgets & gate-digest reuse

Prevent disk amplification (e.g. runaway Rust `target/` and `%TEMP%` worktrees) and redundant full-suite reruns:

```bash
agents resources check                              # Verify >= 50 GB free, <= 2 worktrees, <= 25 GB local target
agents resources env --language rust --shell powershell
agents resources gate-digest                        # Tree + gate command SHA-256 for verifier reuse
```

## Local activation & diagnostics

```bash
agents activate rust --host antigravity
agents doctor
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

MIT License ([LICENSE.md](LICENSE.md)). See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md), and [RELEASING.md](RELEASING.md).
