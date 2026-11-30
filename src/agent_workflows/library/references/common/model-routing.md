# Model and Reasoning Tier Routing

Match model capability and reasoning effort to task complexity instead of invoking heavyweight reasoning models for routine work.

## Tiers

| Tier | Typical Roles & Tasks | Cost / Latency Goal |
| :--- | :--- | :--- |
| `fast` | `brief-planner`, risk-tier triage, file inventory, PR/delivery summaries, gate-digest checks, doc/changelog sync | Lowest latency & token cost (target >= 40% of orchestration/mechanical turns) |
| `standard` | `product-designer`, `engineer`, `verifier`, `operations-reviewer`, bounded feature delivery, focused QA & code review | Balanced accuracy and speed |
| `deep` | `system-architect`, `security-specialist`, `codebase-auditor`, concurrency/crash recovery, numerical correctness, threat modeling | Highest reasoning depth only where architectural or security risk justifies it |

## Native host mapping

| 172X Tier | OpenAI Codex | Google Antigravity | Claude Code | Gemini CLI |
| :--- | :--- | :--- | :--- | :--- |
| `fast` | Lightweight model or `low` reasoning effort | `invoke_subagent(Model="flash")` / `flash_lite` | `model: haiku` (native `.claude/agents/`) | Lightweight/flash model |
| `standard` | Default coding model at `medium` effort | `invoke_subagent(Model="inherit")` | `model: sonnet` (native `.claude/agents/`) | Default model |
| `deep` | Frontier model at `high` reasoning effort | `invoke_subagent(Model="pro")` | `model: opus` (native `.claude/agents/`) | Pro/high-reasoning model |

## Escalation rule

Start at the role's declared `model_tier`. Escalate one tier only on a concrete failure, subtle concurrency/security bug, or architectural conflict. Never downgrade `security-specialist` or `system-architect` on Tier-3 high-risk work.
