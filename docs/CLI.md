# CLI contract

`agents` and `172x-agents` expose the same small command group. The optional, separately
installed root CLI may load it as `172x agents`.

The CLI installs and diagnoses integrations; the selected coding host coordinates workflow steps. It does not run an
agent runtime, call model APIs, manage credentials, or provision external development tools. The
explicit `agents refresh` command may update the isolated user-level 172X CLI tool from a validated
local checkout.

## Install Forge once

```text
agents install <codex|antigravity|claude|gemini|cursor> [--only CAPABILITY_ID]... [--dry-run] [--force]
agents install portable [--target PATH] [--only CAPABILITY_ID]... [--dry-run] [--force]
```

Global installation writes only Forge-managed skills (and native `.claude/agents/172x-*.md` tiered subagents for Claude Code) using portable relative links (`../172x-agents/...`). `agents install portable` writes a cross-host `.agents/skills/172x-*` bundle inside a workspace.

## Resource budgets & gate-digest reuse

```text
agents resources check [--target PATH] [--min-free-gb 50] [--max-product-gb 25] [--max-worktrees 2]
agents resources env [--language rust|python] [--shell posix|powershell] [--shared-root PATH]
agents resources gate-digest [--target PATH]
```

`resources check` is read-only and exits non-zero when free disk headroom, active/prunable/temp worktree counts, or local build footprint exceed configured ceilings. `resources env` prints copy-pasteable shared-cache and compact debug-info settings. `resources gate-digest` hashes the Git tree state and active gate commands so independent verifiers can reuse verified clean gate passes on unchanged trees.

## Refresh a local development checkout

```text
agents refresh [--host codex|antigravity|claude|gemini|cursor] [--source PATH] [--dry-run]
```

Reinstalls the editable `172x-agents` `uv` tool from a validated checkout and updates the selected host's global skills. When invoked from the active `uv`-installed `agents` executable, it hands off the reinstall to a detached external Python worker after process exit so Windows and POSIX file locks are released first; failed refreshes automatically restore the previously backed-up tool environment and shims.

## Uninstall Forge

```text
agents uninstall <codex|antigravity|claude|gemini|cursor> [--only CAPABILITY_ID]... [--dry-run] [--force]
```

## Activate a local quality contract

```text
agents activate [python|rust|typescript|go] [--host codex|antigravity|claude|gemini|cursor] [--path RELATIVE_PATH] [--gate TOOL]... [--dry-run] [--force]
```

Records host, language, and gate IDs in locally ignored `.172x/contexts.toml` and initializes `.git/172x/config.toml` without modifying tracked files or installing external tools.

## Diagnostics

```text
agents doctor [--host codex|antigravity|claude|gemini|cursor] [--target PATH]
```

Read-only validation of the canonical library (including hard byte budgets), installed host skills, executable availability (`codex`, `agy`, `claude`, `gemini`, `agent`), local activation, and gate/Git/GitHub prerequisites across macOS, Windows, and Linux.

## Library and workflows

```text
agents list [--host codex|antigravity|claude|gemini|cursor]
agents domains
agents capabilities
agents providers
agents workflows [--target PATH]
agents show CAPABILITY_ID [--target PATH]
agents validate [--target PATH]
agents [--host codex|antigravity|claude|gemini|cursor] --workflow WORKFLOW_ID [--target PATH] [--no-launch]
```

`list` reports whether globally installed specialist skills are current. `domains`, `workflows`,
and `show` read the bundled Markdown catalog; `show` inspects any bundled specialist, bundled
workflow, or validated local workflow at `.172x/workflows/` along with its byte budget, support
files, and evaluation case count. `validate` deterministically verifies the canonical library,
hard context budgets, and any local `.172x/workflows/` files without running a model.

The bundled `dev` and `dev-loop` workflows accept bounded work that does not require a separate
frontend, backend, security, operational, product, UX, architecture, infrastructure, or threat-
modeling specialist review. Materially specialist work routes to a larger reviewed workflow or a
project-owned workflow. The CLI does not interpret optional graphs or execute roles.

Selecting a bundled workflow validates its global Forge skill, writes ignored
`.172x/active-workflow`, adds `.172x/` to local Git exclude when available, and optionally launches
the selected local `codex`, `claude`, or `gemini` executable. Codex is the default. Project-owned workflows are authoring, listing, and inspection
material only in v0.1; `--workflow`, `$172x run`, and `$172x use` do not select or run them. The CLI
never installs or authenticates hosts.

### Host CLI options

When launching a workflow, unknown root options are forwarded unchanged to the selected local host
executable before the 172X workflow prompt:

```bash
agents --model gpt-5.4 --ask-for-approval never --workflow dev-loop
```

```bash
agents --host claude --model sonnet --workflow dev
agents --host gemini --workflow dev
```

Use only options supported by the selected installed host. Gemini launch adds
`--prompt-interactive` to preserve interactive human gates. 172X does not add permission bypass,
headless, or automatic approval flags. Explicit user-supplied options remain the host's contract.

## GitHub change-request guard

```text
agents github reviewers
agents github reviewer-status --reviewer LOGIN
agents github review PR_NUMBER --reviewer LOGIN --head HEAD_OID --report REPORT
agents github approve PR_NUMBER --reviewer LOGIN --head HEAD_OID --report REPORT
agents github review-threads PR_NUMBER
agents github resolve-thread PR_NUMBER THREAD_ID
agents github merge-policy
agents github gate PR_NUMBER
agents github merge PR_NUMBER
```

Reviewer actions are authorized by local repository configuration in `.git/172x/config.toml`; token
values never belong in that file:

```toml
[github.review]

[[github.review.reviewers]]
login = "172x-reviewer-bot"
token_env = "REVIEWER_GH_TOKEN"
```

Run `agents activate <language>` for the selected Python or Rust profile to create this file
interactively. Its defaults are provider `github`, base branch `main`, merge method `squash`,
reviewer `172x-reviewer-bot`, and token environment variable `REVIEWER_GH_TOKEN`. This mapping is
required only for the guarded GitHub actions below. The standalone PR Reviewer can
inspect a change and return a local recommendation without it. A local `APPROVED` result is not a
GitHub approval. For `dev-loop`, the mapping and exported credentials are required project setup;
the loop validates them before provider review and fails closed when the reviewer identity cannot
access the repository.

The reviewer list is the source of truth; there is no separate reviewer-count setting. Its length
determines the required reviewer count, and every configured reviewer must approve the exact current
pull-request head before `gate` or `merge` can proceed. Each `token_env` names an environment
variable containing that reviewer's token. `reviewer-status` verifies the token's GitHub login and
repository permission without printing the token. `review` publishes a non-approving report review;
`approve` submits and confirms an actual provider approval. Both commands re-check that the pull
request is open, non-draft, authored by a different account, and still at `--head HEAD_OID`.

`review-threads` is read-only. `resolve-thread`, `gate`, and `merge` require an active local context
and fail closed unless the pull request is open, non-draft, clean, targets `main`, has GitHub's
`APPROVED` decision, has no failing or pending reported checks, has no unresolved review threads,
and has approvals from every configured reviewer on the checked head. `merge` repeats that gate,
pins the reviewed head commit, and uses only the configured normal merge method; it never sends
`--admin` or `--auto` and never bypasses repository rules.

### Provider and merge policy

`agents providers` lists registered provider families and implemented capabilities without network
access. Source-control commands remain explicitly namespaced so authentication and provider
semantics are visible. The workflow itself uses provider-neutral change-request, review, and merge
contracts.

Projects select a source-control provider and an explicit merge method in `.git/172x/config.toml`:

```toml
[provider]
family = "source_control"
name = "github"

[merge]
base_branch = "main"
method = "rebase"
```

`agents github merge-policy` displays the configured method, live GitHub-allowed methods, the
provider default, and a PASS or BLOCKED compatibility result. `gate` and `merge` repeat this
compatibility check immediately before acting. Existing projects without local configuration retain
the v0.1 GitHub and profile defaults for compatibility. A legacy root `172x.toml`, if present, is
migrated by activation and remains a read-only fallback.
