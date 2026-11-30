---
name: 172x
description: Lightweight, platform-agnostic 172X engineering workflows and specialists for risk-tiered delivery, design-first product craft, independent verification, and resource hygiene.
---

# 172X Agents

Run risk-tiered workflows or invoke any specialist skill directly (`172x-<capability-id>`). Keep context lean: load only the selected workflow, the active role, and the specific `references/` or `assets/` files activated by the task.

## Commands

- `list`: Summarize installed workflows (`references/workflows/`) and roles (`references/agents/`) with their `model_tier`. Do not delegate.
- `show <id>`: Summarize one workflow or role without starting it.
- `run <workflow>`: Read `references/workflows/<workflow>.md` completely, confirm the user's task, and execute its stages.
- `use <workflow>`: Confirm the workflow for the next run without altering in-flight work.

If no workflow is named, `.172x/active-workflow` is advisory only; confirm or select the smallest risk-appropriate lane:
- **Tier 1 (`fast`)**: bugfixes, UI polish, docs, small refactors (`engineer` → `verifier`).
- **Tier 2 (`dev`)**: standard vertical slices with UX craft + independent verification.
- **Tier 3 (`product`)**: new products, major architecture, auth/money/migrations/production releases.
- **Guarded PR loop (`dev-loop`)**: opt-in branch-to-merged-`main` GitHub workflow with fail-closed checks.

## Coordination rules

1. **Progressive disclosure:** Read only the selected workflow and active role file before delegating. Do not preload unselected roles or references.
2. **Model & reasoning tiering:** Honor each role's `model_tier` (`fast`, `standard`, `deep`) using `references/common/model-routing.md` and the host's native subagent model controls.
3. **True independence, once per stage:** Delegate bounded work to a separate native subagent (or native custom agent when installed). Dispatch one active subagent per stage; never let an implementer approve its own work.
4. **Resource & gate discipline:** Run `agents resources check` before creating worktrees or heavy native builds (`references/common/resource-and-workspace-policy.md`). Reuse verified `agents resources gate-digest` results on unchanged trees so verifiers focus on behavioral, negative, and UX checks instead of redundant full rebuilds.
5. **Compact handoffs:** Require every specialist to end with the 6-line `## Handoff` block in `references/common/evidence-and-handoff.md`.
6. **Bounded loops & human gates:** Cap review returns at **2 cycles** (never weaken criteria). Stop at every human design, build, usability, or release gate. Never claim unrun tests, approvals, or merges.

Prompt-only coordination cannot by itself guarantee exactly-once execution across interruptions; rely on visible Git/artifact state and deterministic CLI guards (`agents resources`, `agents github`).
