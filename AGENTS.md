# Repository instructions for 172X Agents

172X Agents (`mastylolabs/172x-agents`) is a lightweight, platform-agnostic Markdown library and Python CLI for AI-agent workflows across **OpenAI Codex**, **Google Antigravity**, **Claude Code**, **Gemini CLI**, and **Cursor**.

## Architecture & minimalism boundaries

- The host (Codex, Antigravity, Claude Code, Gemini CLI, Cursor) is the runtime and coordinator.
- Do **not** add a workflow engine, database, scheduler, daemon, telemetry, MCP server, or model API client.
- Keep runtime dependencies strictly limited to Typer + Python standard library.
- Use `shell=False` argument lists for every subprocess call; never interpolate user input into shells or follow symlinks on managed paths.

## Canonical library contract (`src/agent_workflows/library/`)

- **Agents** require flat scalar frontmatter (`id`, `name`, `description`, `version`, `model_tier` in `fast|standard|deep`) and 6 ordered sections: `Domain`, `Mission`, `Routing` (`**Use this agent when:**` / `**Do not use this agent when:**`), `Method`, `Deliverable & handoff`, `Boundaries`.
- **Workflows** require flat scalar frontmatter (`id`, `name`, `description`, `version`) and 9 ordered sections.
- **Hard context budgets** enforced by `validate_library()`:
  - Agent core <= **2,560 bytes** (2.5 KB)
  - Agent support closure <= **12,288 bytes** (12 KB)
  - Total operational library <= **102,400 bytes** (100 KB)
- References must not cross-link unrelated templates/references; avoid rubric-overfitted copy-paste boilerplate.
- Every agent has one version-aligned 6-category TOML fixture under `evaluations/v1/cases/`.

## Host projections & resources

- Skill wrappers use portable relative links (`../172x-agents/...`) with zero hardcoded `$CODEX_HOME` paths.
- Supported hosts: `codex` (`~/.codex`), `antigravity` (`~/.gemini/config`), `claude` (`~/.claude` + native `agents/172x-*.md` tiered subagents), `gemini` (`~/.gemini`), `cursor` (`~/.cursor`), plus workspace-portable `.agents/skills/` via `agents install portable`.
- `agents resources check|env|gate-digest` provides read-only disk/worktree budgets, shared cache env, and tree-SHA gate digests without mutating user files.

## Quality gate

Run before completing any change:

```bash
uv run --extra dev ruff format --check .
uv run --extra dev ruff check .
uv run --extra dev mypy
uv run --extra dev pytest -q
uv run --extra docs mkdocs build --strict
```

Regenerate `forge/src/data/catalog.generated.json` with `uv run python scripts/generate_forge_catalog.py` after canonical library changes.
