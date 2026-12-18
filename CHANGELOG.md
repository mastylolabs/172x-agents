# Changelog

All notable changes to 172X Agents are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Native **Cursor** host integration (`agents install cursor`, `~/.cursor/skills/172x-*`, slash invocation `/172x-*`, and Cursor `agent` CLI launch).
- Native **Claude Code** and **Gemini CLI** host integrations alongside Codex.
- **Linux** platform support in `agents doctor` and CI matrix verification (`macos-latest` + `ubuntu-latest`).
- **TypeScript** (`tsc`, `eslint`, `vitest` with non-installing lockfile runner detection) and **Go** (`go vet`, `go test`) local language activation profiles.
- Two new curated operational specialists with deep conditional references, deliverable templates, and 6-scenario evaluation fixtures:
  - `root-cause-debugger` (Quality): hypothesis-driven minimal reproduction and root-cause isolation before code changes.
  - `database-migration-specialist` (Platform): expand/contract zero-downtime schema changes, lock/backfill bounds, and reversibility contracts.
- `agents validate [--target PATH]` command to deterministically verify the bundled library and local `.172x/workflows/*.md` files.
- Upgraded `agents show <CAPABILITY_ID>` to inspect both specialists and workflows along with their core word count, conditional support closure, and evaluation coverage.
- Thin-core footprint metadata (`coreWords`, `supportFiles`, `evalCases`), workflow selector, and language activation selector in the Forge catalog UI.
- Open-source community governance additions: `CHANGELOG.md`, `SUPPORT.md`, and anti-bloat specialist proposal issue template.

## [0.1.1] - 2026-11-25

### Added
- `principal-infrastructure-architect` specialist role, infrastructure decision reference, assessment template, and evaluation fixture.
- Rust local activation profile (`cargo fmt`, `cargo clippy`, `cargo test`) and typed provider capability registry (`source_control:github`).
- `agents refresh` command for local checkout development.

## [0.1.0] - 2026-11-01

### Added
- Initial public release of the Markdown-first 172X Agents library, standalone multi-platform CLI installers (`install.sh` / `install.ps1`), Codex native skills, four bundled workflows (`dev`, `dev-loop`, `idea-to-build`, `idea-to-product`), v1 evaluation fixture suite, and Forge catalog site.
