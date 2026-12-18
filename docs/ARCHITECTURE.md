# Architecture

172X Agents is a lightweight, platform-agnostic Markdown library and Python CLI—not an agent runtime. Coding hosts (**Codex**, **Antigravity**, **Claude Code**, **Gemini CLI**, **Cursor**) execute and delegate work; 172X supplies concise capability contracts, risk-tiered workflows, model-tier guidance, deterministic resource/gate checks, and guarded GitHub PR operations.

## Canonical library (`src/agent_workflows/library/`)

```text
library/
├── agents/{product,design,platform,quality,security}/*.md   (10 roles, <= 2.5 KB each)
├── workflows/{fast,dev,dev-loop,product}.md                 (4 risk-tiered workflows)
├── references/{common,design,platform,quality,security}/*.md (9 focused guides)
├── assets/*.md                                               (6 compact templates)
├── codex/SKILL.md + agents/openai.yaml
├── hosts/requirements.md
├── profiles/languages/{python,rust,typescript,go}.toml
└── evaluations/v1/{README.md,rubric.md,cases/*.toml}
```

### Enforced context-efficiency budgets

`agent_workflows.library.validate_library()` deterministically enforces hard ceilings so prompt bloat cannot creep back in:

- **Agent core:** `<= 2,560 bytes` (2.5 KB)
- **Agent support closure:** `<= 12,288 bytes` (12 KB)
- **Total operational library:** `<= 102,400 bytes` (100 KB; currently ~52 KB)

References do not cross-link unrelated templates or guides, keeping focused installations minimal and progressive disclosure genuine.

## Portable host projections

All generated `SKILL.md` wrappers use **relative links** (`../172x-agents/references/...`) rather than hardcoded `$CODEX_HOME` environment strings:

- **Codex (`codex`):** `~/.codex/skills/172x-*` + `agents/openai.yaml`.
- **Antigravity (`antigravity`):** `~/.gemini/config/skills/172x-*` with native `invoke_subagent(Model=...)` tier mapping.
- **Claude Code (`claude`):** `~/.claude/skills/172x-*` plus native custom subagents under `~/.claude/agents/172x-<role>.md` with explicit `model: haiku|sonnet|opus` tiering.
- **Gemini CLI (`gemini`):** `~/.gemini/skills/172x-*`.
- **Cursor (`cursor`):** `~/.cursor/skills/172x-*`.
- **Portable workspace (`portable`):** `.agents/skills/172x-*` for cross-host project sharing.

## Resource management & gate-digest reuse

`src/agent_workflows/resources.py` provides pure stdlib read-only guards:

- `agents resources check` enforces free disk headroom (`>= 50 GB`), Git worktree caps (`<= 2` active, `0` prunable, `0` in system temp dirs), and local build footprint ceilings (`<= 25 GB`).
- `agents resources env` outputs shared `CARGO_TARGET_DIR`, `CARGO_PROFILE_DEV_DEBUG=line-tables-only`, `CARGO_INCREMENTAL=0`, and optional `RUSTC_WRAPPER=sccache` without mutating host files.
- `agents resources gate-digest` hashes the Git tree state and active gate commands so independent verifiers can confirm an unchanged tree and focus on behavioral/UX checks instead of redundant full rebuilds.

## Provider capability layer

`ProviderRegistry` exposes typed protocols for implemented source-control adapters (`source_control:github`). Local policy lives in `.git/172x/config.toml` (ignored by Git); secrets remain in environment variables named by `token_env`. Merge guards always re-verify live checks, approvals on the exact PR head, and resolved review threads via `shell=False` `gh` commands.
