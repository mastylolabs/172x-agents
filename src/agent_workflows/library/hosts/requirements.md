## Host requirements

Use this host's native delegation tools to run independent specialist roles cleanly:

- **Google Antigravity:** Use `invoke_subagent` with `Model="flash"` (`fast`), `Model="inherit"` (`standard`), or `Model="pro"` (`deep`), passing only the active role file and task handoff—never the full library.
- **Claude Code:** Use the installed native subagents under `agents/172x-<role>.md` (which encode `model` tiers) or native Task delegation with the active role file.
- **Codex / Gemini CLI:** Delegate to an independent native subagent with the active role file and respect its `model_tier` guidance (`references/common/model-routing.md`).

If independent delegation is unavailable in the current session, stop and report the missing capability rather than substituting implementer self-review. Resolve relative links (`../172x-agents/references/...`, `../172x-agents/assets/...`) from the installed skills directory; never run nested host CLIs to simulate delegation.
