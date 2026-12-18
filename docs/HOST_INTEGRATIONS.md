# Host integrations

172X Agents installs portable relative-linked skills across **Codex**, **Antigravity**, **Claude Code**, **Gemini CLI**, **Cursor**, and cross-host **`.agents/skills/`** workspaces.

## Native locations

| Host ID | Install location | Override env var | Native extras |
| :--- | :--- | :--- | :--- |
| `codex` | `~/.codex/skills/172x-*` | `CODEX_HOME` | `agents/openai.yaml` picker metadata |
| `antigravity` | `~/.gemini/config/skills/172x-*` | `ANTIGRAVITY_HOME` | Native `invoke_subagent(Model=...)` tier mapping (`flash`/`inherit`/`pro`) |
| `claude` | `~/.claude/skills/172x-*` | `CLAUDE_CONFIG_DIR` | Native custom subagents at `~/.claude/agents/172x-<role>.md` with `model: haiku|sonnet|opus` |
| `gemini` | `~/.gemini/skills/172x-*` | `GEMINI_CLI_HOME` (parent of `.gemini`) | `--prompt-interactive` CLI launch |
| `cursor` | `~/.cursor/skills/172x-*` | `CURSOR_CONFIG_DIR` | Slash invocation (`/172x-*`) in Agent chat and Cursor `agent` CLI launch |
| `portable` | `<workspace>/.agents/skills/172x-*` | `--target PATH` | Single cross-host bundle for Antigravity, Codex, Claude, and Cursor |

## Install & launch examples

```bash
agents install antigravity --only dev
agents --host antigravity --workflow dev

agents install claude --only fast
agents --host claude --workflow fast

agents install codex --only dev-loop
agents --host codex --workflow dev-loop

agents install cursor --only root-cause-debugger
agents --host cursor --workflow dev

agents install portable --target .
```

## Model tiering across hosts

| 172X `model_tier` | Codex | Antigravity | Claude Code | Gemini CLI |
| :--- | :--- | :--- | :--- | :--- |
| `fast` | Lightweight / low effort | `Model="flash"` | `model: haiku` | Flash / lightweight |
| `standard` | Default / medium effort | `Model="inherit"` | `model: sonnet` | Default |
| `deep` | Frontier / high effort | `Model="pro"` | `model: opus` | Pro / high reasoning |

Independent verification requires host-native independent delegation; if unavailable, stop rather than substituting self-review.
