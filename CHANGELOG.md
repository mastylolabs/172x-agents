# Changelog

All notable changes to 172X Agents are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.1] - 2026-12-19

### Fixed
- Updated `darwin-arm64` standalone release runner from retired `macos-14` to `macos-15` in `.github/workflows/release.yml`.

## [0.2.0] - 2026-12-18

### Added
- Native **Google Antigravity** (`~/.gemini/config/skills/172x-*`), **Claude Code** tiered custom subagents (`~/.claude/agents/172x-*.md`), **Gemini CLI**, **Cursor** (`~/.cursor/skills/172x-*`, `/172x-*`, Cursor `agent` CLI launch), and workspace-portable `.agents/skills/` (`agents install portable`).
- **TypeScript** (`tsc`, `eslint`, `vitest` with non-installing `pnpm exec` / `npx --no-install` / `bunx --no-install` runner detection) and **Go** (`go vet`, `go test`) local language activation profiles.
- Two lean V2 specialists (within the 2.5 KB core / 12 KB closure hard budgets) with conditional references, templates, and 6-category evaluation fixtures:
  - `root-cause-debugger` (Quality · `standard`): minimal reproduction and falsifiable hypothesis elimination before code edits.
  - `database-migration-specialist` (Platform · `deep`): expand/contract zero-downtime schema changes, lock/backfill bounds, and reversibility contracts.
- `agents validate [--target PATH]` command to deterministically verify the library, context byte budgets, and local `.172x/workflows/*.md` files.
- `agents resources check|env|gate-digest`, cross-platform Windows readiness, and safe post-exit `agents refresh` handoff with backup recovery.
- Forge UI enhancements: Cursor host support, TypeScript/Go activation selector, workflow selection in the Install builder, and deterministic context-budget footprint (`coreBytes`, `closureBytes`, `supportFiles`, `evalCases`).
- Open-source governance & community files: `CHANGELOG.md`, `SUPPORT.md`, `.github/ISSUE_TEMPLATE/config.yml`, and anti-bloat `role_proposal.yml`.

### Changed
- Lean V2 architecture: consolidated to 10 concise `<= 2.5 KB` capability roles with `model_tier` (`fast`, `standard`, `deep`), hard byte-budget enforcement (`<= 100 KB` total library), portable relative skill links, and 4 risk-tiered workflows (`fast`, `dev`, `dev-loop`, `product`).
- Upgraded `agents show <CAPABILITY_ID>` to inspect both specialists and workflows with model tier, core/closure byte footprint, conditional support files, and evaluation coverage.
- Switched PR CI and PyPI wheel builds to fast Linux-only (`ubuntu-latest`), keeping macOS/Windows runners strictly for tagged standalone binary releases in `release.yml`.

## [0.1.1] - 2026-08-31

### Added
- Rust local activation profile (`cargo fmt`, `cargo clippy`, `cargo test`), typed provider capability registry (`source_control:github`), and `agents refresh`.

## [0.1.0] - 2026-08-18

### Added
- Initial release of the Markdown-first 172X Agents library, standalone multi-platform CLI installers (`install.sh` / `install.ps1`), Codex native skills, v1 evaluation fixture suite, and Forge catalog site.

[Unreleased]: https://github.com/mastylolabs/172x-agents/compare/v0.2.1...HEAD
[0.2.1]: https://github.com/mastylolabs/172x-agents/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/mastylolabs/172x-agents/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/mastylolabs/172x-agents/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/mastylolabs/172x-agents/releases/tag/v0.1.0
