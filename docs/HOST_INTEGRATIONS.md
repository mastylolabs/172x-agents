# Host integrations

172X installs native skills for **Codex**, **Claude Code**, **Gemini CLI**, and **Cursor**. The selected host
coordinates the work. Canonical specialist and workflow Markdown, references, and assets remain
the same across hosts; 172X does not execute agents or call model APIs.

## Install and select

```bash
agents install claude
agents install gemini --only dev
agents install cursor --only dev
agents --host claude --workflow dev
agents --host gemini --workflow dev
agents --host cursor --workflow dev
```

Replace the host with `codex` to use Codex. Omitted `--host` defaults to Codex for workflow launch,
activation, listing, and refresh. `doctor` defaults to the active local context's host, falling back
to Codex. Pass `--host` after a subcommand for that subcommand's host selection:

```bash
agents activate python --host claude
agents doctor --host claude
agents list --host gemini
agents refresh --host gemini --dry-run
agents uninstall gemini --dry-run
```

Existing version-1 activation contexts without `host` continue to load as Codex. New contexts
persist their explicit host alongside language and gates.

All hosts support full or repeatable `--only` selection, idempotence, `--dry-run`, conflicting-file
refusal, and explicit `--force`. A workflow includes its specialists and transitive support.
Uninstallation removes only exact namespaced directories. Native settings, authentication,
permissions, project instruction files, and unrelated skills are preserved.

## Native locations and invocation

| CLI host ID | Default skill location | Environment override | Use in an existing session |
| --- | --- | --- | --- |
| `codex` | `~/.codex/skills/172x-*` | `CODEX_HOME` replaces `.codex` | Select **172X · …** from `/skills` |
| `claude` | `~/.claude/skills/172x-*` | `CLAUDE_CONFIG_DIR` replaces `.claude` | `/172x-dev`, `/172x-principal-architect`, `/172x-agents list` |
| `gemini` | `~/.gemini/skills/172x-*` | `GEMINI_CLI_HOME` replaces the parent of `.gemini` | Ask to activate `172x-dev`, `172x-principal-architect`, or `172x-agents` |
| `cursor` | `~/.cursor/skills/172x-*` | `CURSOR_CONFIG_DIR` replaces `.cursor` | `/172x-dev`, `/172x-principal-architect`, `/172x-agents list` in Agent chat |

The coordinator's directory is `172x-agents`. Codex retains the existing `172x` catalog skill name;
the other hosts use `172x-agents` as both directory and skill name. All direct capabilities use
`172x-<capability-id>`. Codex alone receives `agents/openai.yaml` picker metadata.

Claude Code discovers personal `SKILL.md` files and exposes skills as slash invocations, as described
in [Claude Code's skill documentation](https://code.claude.com/docs/en/skills). Its configuration
root follows [`CLAUDE_CONFIG_DIR`](https://code.claude.com/docs/en/env-vars).

Gemini CLI discovers user skills beneath `.gemini/skills`; inspect them with `/skills list` and
refresh discovery with `/skills reload`. Native activation may require consent. See
[Gemini CLI skills](https://geminicli.com/docs/cli/skills/) and the
[`GEMINI_CLI_HOME` configuration](https://geminicli.com/docs/reference/configuration/).

Cursor discovers personal `SKILL.md` skills beneath `~/.cursor/skills/` (`CURSOR_CONFIG_DIR`
overrides `.cursor`) and exposes slash invocations such as `/172x-dev` in Agent chat and the
Cursor Agent CLI (`agent`).

Start a new host session after installation if discovery has not refreshed. Host settings, disabled
skills, trust, or higher-precedence skills may affect discovery; `doctor` checks managed files and
executable presence, rather than claiming to observe the host's live skill registry.

## Launch and delegation

Workflow selection validates all required installed files for the selected host before writing
ignored `.172x/active-workflow`. That file still contains only the workflow ID; it is neither a host
preference nor run history. Use `--no-launch` to select and receive native invocation guidance.

The launcher passes the selected skill as an initial prompt to `codex`, `claude`, or Cursor's
`agent` CLI. Gemini uses `--prompt-interactive` with a skill activation request, following the
[Gemini CLI reference](https://geminicli.com/docs/cli/cli-reference/). Unknown root options pass
through unchanged to the selected executable. No authentication, host installation, permission
bypass, or automatic approval flag is added. If Cursor's `agent` CLI is not installed, use
`--no-launch` and invoke `/172x-<workflow>` directly inside Cursor Agent chat.

Workflow skills do not register native custom subagent types. Before coordination, the Claude and
Gemini catalog instructions require the host session to provide native independent delegation.
Without it, stop and report the missing capability; obtain a capable session or independent human
handoff. Sequential independent delegation is acceptable when parallel work is unavailable.
Gemini CLI's built-in `generalist` can receive complete 172X role instructions without custom
subagent registration; see [Gemini CLI subagents](https://geminicli.com/docs/core/subagents/).
Implementation, QA, and review remain independent, human gates still stop for decisions, and all
provider guards remain in place. Direct specialist skills can be used without workflow delegation.

Installer, reference, diagnostic, and subprocess tests verify deterministic integration behavior.
They do not certify skill discovery on every host version or repeated model behavior. The shared
manual evaluation protocol remains the source of behavioral evidence; `dev-loop` remains
[experimental](DEV_LOOP_VALIDATION.md) on every host.
