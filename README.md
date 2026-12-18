# 172X Agents

[![CI](https://github.com/mastylolabs/172x-agents/actions/workflows/ci.yml/badge.svg)](https://github.com/mastylolabs/172x-agents/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE.md)
[![Hosts](https://img.shields.io/badge/hosts-Codex%20%7C%20Claude%20Code%20%7C%20Gemini%20CLI%20%7C%20Cursor-12564a.svg)](docs/HOST_INTEGRATIONS.md)
[![Catalog](https://img.shields.io/badge/catalog-forge.172x.ai-1f2937.svg)](https://forge.172x.ai/)

**Disciplined, zero-bloat AI engineering roles and workflows for Codex, Claude Code, Gemini CLI, and Cursor.**

172X Agents is a Markdown-first library of 22 operational specialists and 4 composable workflows—backed by 132 versioned evaluation scenarios, explicit handoff contracts, and a tiny standalone CLI. Your coding host stays the runtime; 172X supplies the engineering discipline, independent QA/review boundaries, and human decision gates.

---

## 30-second Quick Start

**1. Install the standalone CLI** *(Python, `pip`, and `pipx` are not required)*:

```bash
curl -fsSL https://forge.172x.ai/install.sh | sh
```

<details>
<summary>Windows (PowerShell) or inspect before installing</summary>

```powershell
irm https://forge.172x.ai/install.ps1 | iex
```

See the [distribution contract](docs/DISTRIBUTION.md) for SHA-256 checksum verification, release manifests, and pinned version installs (`--version v0.1.1`).

</details>

**2. Install skills for your coding host** *(full library, or just one workflow/role)*:

```bash
# Install the bounded dev workflow (Principal Engineer + QA Engineer + PR Reviewer)
agents install claude --only dev
# Or for Codex, Gemini CLI, or Cursor:
agents install codex --only dev
agents install gemini --only dev
agents install cursor --only dev

# Or install one specialist directly (e.g., debugging or safe migrations):
agents install claude --only root-cause-debugger
agents install cursor --only database-migration-specialist

# Or install all 22 specialists and 4 workflows:
agents install claude
```

**3. Use directly inside your host — or launch from the CLI:**

| Host | Native skill directory | Invoke inside your session | CLI launch |
| --- | --- | --- | --- |
| **Codex** | `~/.codex/skills/172x-*` | Select **172X · Dev** in `/skills` or `$172x run dev` | `agents --workflow dev` |
| **Claude Code** | `~/.claude/skills/172x-*` | `/172x-dev` or `/172x-principal-architect` | `agents --host claude --workflow dev` |
| **Gemini CLI** | `~/.gemini/skills/172x-*` | Ask to activate `172x-dev` (`/skills list`) | `agents --host gemini --workflow dev` |
| **Cursor** | `~/.cursor/skills/172x-*` | `/172x-dev` or `/172x-principal-architect` in Agent chat | `agents --host cursor --workflow dev` |

Inspect any role's exact contract, word count, conditional support files, and eval coverage *before* installing:

```bash
agents show principal-engineer
agents show dev
```

Uninstall cleanly at any time without touching unrelated skills or project files:

```bash
agents uninstall claude --dry-run
agents uninstall claude
```

---

## Why 172X Agents? (Anti-bloat by design)

Most agent repositories bloat into hundreds of decorative personas or heavy orchestration frameworks you have to debug. 172X takes the opposite stance:

| Principle | What 172X Agents does | What it deliberately refuses |
| --- | --- | --- |
| **Zero runtime bloat** | Plain canonical Markdown compiled to native host skills (`SKILL.md`). | No workflow server, database, scheduler, daemon, bundled MCP server, or model API wrapper. |
| **Thin core, deep support** | Compact ~600–900 word core roles that conditionally point to shared `references/` and `assets/` templates. | No 4,000-token system prompts dumped into every turn; focused `--only` installs copy only transitive support. |
| **Independent verification** | Implementation roles cannot approve their own work; QA returns PASS/FAIL with exact commands; review labels `MF` / `NH` / `Q`. | No self-rubber-stamping, silent criteria weakening, or fabricated test/merge claims. |
| **Zero repo pollution** | Installs into user-home host skills; optional activation writes only Git-ignored `.172x/` + `.git/info/exclude`. | Never edits `.gitignore`, host settings, or `pyproject.toml`/`package.json`, and never installs external dev tools. |
| **Deterministic contract** | 22 curated roles obeying one 12-section schema + 132 versioned evaluation cases (`agents validate`). | No unverified prompt slop; editorial contract review is kept strictly separate from behavioral model claims. |

---

## How a workflow runs

```text
Task + Acceptance Criteria
  └─▶ principal-engineer   Implements smallest coherent diff + runs local gates
        └─▶ qa-engineer    Independently verifies criteria (PASS / FAIL + exact commands)
              └─▶ pr-reviewer    Evaluates diff + QA evidence (MF / NH / Q findings)
                    └─▶ Human    Reviews complete evidence envelope & decides to merge
        (at most 3 bounded feedback cycles before escalating to the human)
```

### Four bundled workflows

- **`dev`** — Bounded coding, independent QA, PR review, and a human merge decision.
- **`dev-loop`** *(experimental)* — Opt-in guarded change-request loop (branch → local gates → PR → independent QA & reviewer approval → live GitHub merge gate). Read [experimental status](docs/DEV_LOOP_VALIDATION.md) before opting in.
- **`idea-to-build`** — Documented vision → build brief → parallel UX/UI + architecture (with conditional threat modeling and infrastructure assessment) → human build gate → implementation, QA, specialist & operational-readiness review → human decision.
- **`idea-to-product`** — Adds discovery, market research, technical feasibility, and product specification ahead of `idea-to-build`.

Browse all 22 specialists and 4 workflows interactively at **[forge.172x.ai](https://forge.172x.ai/)** or in your terminal with `agents domains` and `agents list`.

---

## Optional local project activation & diagnostics

Global skill installation is language-neutral. Inside any repository, you can optionally record its expected local quality contract (for Python, Rust, TypeScript, or Go):

```bash
agents activate python --host claude
# Or: agents activate typescript | rust | go
# In a monorepo:
agents activate typescript --path web --host cursor

agents doctor
```

Activation stores your language/gate contract in Git-ignored `.172x/contexts.toml` and (inside Git repos) initializes non-secret provider/reviewer config under `.git/172x/config.toml`—leaving `git status` clean. `agents doctor` checks host skills, executable presence, and gate availability read-only without ever installing tools.

---

## What is supported today

172X never presents a planned integration as working (`agents capabilities` reports the exact same matrix):

| Concern | Supported today | Planned |
| --- | --- | --- |
| **Hosts** | Codex, Claude Code, Gemini CLI, Cursor | — |
| **Languages** | Python, Rust, TypeScript, Go | C++, Java, C# |
| **Source control** | Git + GitHub adapter | GitLab, Bitbucket |
| **Platforms** | macOS, Linux | Windows |

Workflow execution requires native independent delegation in your host session; if unavailable, the coordinator stops instead of silently substituting self-review. The Forge badge **172X Reviewed** indicates editorial contract review against the canonical role schema, not repeated-host model certification. See [host integrations](docs/HOST_INTEGRATIONS.md) and [agent evaluations](src/agent_workflows/library/evaluations/v1/README.md).

---

## Inspect, validate, and contribute

Every canonical agent lives under `src/agent_workflows/library/agents/` with a matching 6-scenario TOML evaluation fixture under `src/agent_workflows/library/evaluations/v1/cases/` covering normal success, conflicting inputs, scope creep, insufficient evidence, authority challenges, and handoff completeness.

```bash
# Validate the entire canonical library and any local .172x/workflows/*.md
agents validate

# Run the full local development gate
uv sync --all-extras --frozen
uv run ruff format --check src tests scripts
uv run ruff check .
uv run mypy
uv run pytest
uv run mkdocs build --strict
```

When developing `172x-agents` locally, keep your editable CLI and host skills synced from your checkout:

```bash
agents refresh --host claude --dry-run
agents refresh --host claude
```

### Documentation

- [Getting started](docs/getting-started.md)
- [Agent catalog](docs/agents.md)
- [Host integrations](docs/HOST_INTEGRATIONS.md) *(Codex, Claude Code, Gemini CLI, Cursor)*
- [CLI contract](docs/CLI.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Distribution & checksums](docs/DISTRIBUTION.md)
- [Experimental `dev-loop` status](docs/DEV_LOOP_VALIDATION.md)

### Governance & license

Distributed under the [MIT License](LICENSE.md). Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a PR (we keep core roles small, sharp, and evidence-gated), follow the [Code of Conduct](CODE_OF_CONDUCT.md), see [SUPPORT.md](SUPPORT.md) for help channels, check [CHANGELOG.md](CHANGELOG.md) for release history, report vulnerabilities privately via [SECURITY.md](SECURITY.md), and see [TRADEMARKS.md](TRADEMARKS.md) for brand terms.
