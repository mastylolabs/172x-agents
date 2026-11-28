# 172X Agents

Markdown-first, composable AI-agent workflows for Codex, Claude Code, and Gemini CLI.

172X Agents gives coding hosts a focused library of specialist roles and workflow playbooks. The host runs the agents; 172X defines how they collaborate.

## Start small

```bash
curl -fsSL https://forge.172x.ai/install.sh | sh
agents install codex
agents activate python
agents --workflow dev
```

Windows users can use the pinned PowerShell installer:

```powershell
irm https://forge.172x.ai/install.ps1 | iex
```

The `dev` workflow coordinates independent Principal Engineer, QA Engineer, and PR Reviewer roles,
then stops for a human merge decision.

Forge installation is global and language-neutral. Python and Rust are supported local activation
profiles today. Codex, Claude Code, and Gemini CLI support native skills and CLI launch. Platform
readiness recognizes macOS and Windows; other languages and Linux remain planned. Windows
recognition does not certify end-to-end workflow reliability; host, gate, Git, and GitHub CLI probes
still apply.

For a repository that deliberately opts in, `dev-loop` takes a task through branch creation,
engineering gates, pull-request creation, independent review, and a guarded merge path. It remains
experimental; see [experimental status](DEV_LOOP_VALIDATION.md) before using it.

## Build from a documented vision

The `idea-to-build` workflow turns your idea, vision, and named documentation into a traceable
build brief, compatible UX/UI and architecture, conditional preimplementation threat and
infrastructure assessment, an explicit human build gate, implementation, QA, applicable specialist
and operational-readiness review, and a final human decision.

## Go from idea to product

The `idea-to-product` workflow adds discovery, research, feasibility, and product specification,
then follows the same reviewed build path through UX/UI, architecture, conditional specialist
contracts, implementation, QA, specialist review, and human decisions.

Use the complete workflow or create a smaller Markdown workflow containing only the roles you need.

## Lightweight architecture

- Markdown agents and workflows
- Global namespaced skills for Codex, Claude Code, and Gemini CLI
- Ignored local language and gate activation state
- Advisory `doctor` checks that never install external tools
- Independent `agents` and `172x-agents` commands
- Optional `172x agents` ecosystem integration
- No workflow server, database, or bundled MCP service

[Get started](getting-started.md), browse the [agent catalog](agents.md), or read the
[architecture](ARCHITECTURE.md) or [distribution contract](DISTRIBUTION.md).
