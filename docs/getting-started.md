# Getting started

## 1. Install global skills for your host

```bash
agents install codex        # OpenAI Codex
agents install antigravity  # Google Antigravity
agents install claude       # Claude Code (skills + native tiered subagents)
agents install gemini       # Gemini CLI
agents install cursor       # Cursor (skills + slash commands)
```

Or export a portable `.agents/skills/` bundle into a repository:

```bash
agents install portable --target .
```

## 2. Activate a project context (optional)

Record expected local language gates without modifying tracked files:

```bash
agents activate rust --host antigravity
# Supported languages: python, rust, typescript, go
agents doctor
agents validate
```

## 3. Configure resource budgets & run a risk-tiered workflow

```bash
agents resources check
agents resources env --language rust --shell posix
```

Choose the smallest workflow matching your task risk:

- **Tier 1 (`fast`)**: bugfixes, UI polish, docs (`engineer` → `verifier`).
- **Tier 2 (`dev`)**: vertical feature slices with design craft and runnable owner walkthrough.
- **Tier 3 (`product`)**: new products, architecture, auth/money/migrations, production releases.
- **Guarded PR loop (`dev-loop`)**: opt-in branch-to-PR workflow with `agents github gate` and `agents github merge`.
