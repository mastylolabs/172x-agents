# 172X Agents

Lightweight, platform-agnostic AI-agent workflows for **OpenAI Codex**, **Google Antigravity**, **Claude Code**, **Gemini CLI**, and **Cursor**.

172X Agents ships **10 concise capability roles**, **4 risk-tiered workflows**, **model/reasoning tiering**, and **deterministic resource/gate checks** in a sub-65 KB Markdown library—with zero bespoke agent runtime, database, or daemon.

## Start small

```bash
agents install antigravity   # or codex | claude | gemini | cursor | portable
agents activate rust --host antigravity
agents resources check
agents --host antigravity --workflow dev
```

Choose the smallest risk-appropriate workflow:

- **`fast` (Tier 1):** bugfixes, UI polish, docs (`engineer` → `verifier`).
- **`dev` (Tier 2):** standard vertical slices with design-first UX craft and owner walkthrough.
- **`product` (Tier 3):** new products, major architecture, auth/money/migrations, production releases.
- **`dev-loop` (Guarded PR):** opt-in branch-to-PR workflow with fail-closed `agents github` merge gates.

[Get started](getting-started.md), browse the [agent catalog](agents.md), or read [architecture](ARCHITECTURE.md), [CLI contract](CLI.md), and [host integrations](HOST_INTEGRATIONS.md).
