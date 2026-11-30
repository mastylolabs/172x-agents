# Codex integration

Install 172X Agents once for your Codex user profile:

```bash
agents install codex
```

Global skills are written under `$CODEX_HOME/skills/172x-*` (default `~/.codex/skills/172x-*`) using portable relative links (`../172x-agents/...`) and `agents/openai.yaml` picker metadata.

Install only selected capabilities with `--only`:

```bash
agents install codex --only fast
agents install codex --only dev
agents install codex --only system-architect --only security-specialist
```

Or install a cross-host `.agents/skills/` bundle directly inside a workspace with:

```bash
agents install portable --target .
```

## Use a capability

- Open `/skills` and select **172X · Fast Lane**, **172X · Dev**, **172X · Dev Loop**, **172X · Product Delivery**, or any direct specialist (`172X · Engineer`, `172X · Verifier`, etc.).
- Launch from the terminal with `agents --workflow dev`.
- Honor each role's `model_tier` (`fast`, `standard`, `deep`) and run `agents resources check` before heavy builds or worktrees.

Remove Forge skills safely without touching unrelated skills or `config.toml`:

```bash
agents uninstall codex [--only CAPABILITY_ID] [--dry-run]
```
