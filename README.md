# 172X Agents

Markdown-first, composable AI-agent workflows with a typed provider ecosystem.

172X Agents gives coding-agent hosts a focused library of specialists and workflow playbooks—from
idea discovery and architecture through implementation, QA, review, and a human decision. Codex,
Claude Code, or Gemini CLI is the runtime and coordinator; 172X defines the roles, handoffs, evidence, boundaries, and explicit
provider capabilities that workflows may use.

## Install

Install the latest stable standalone CLI; Python, `pip`, and `pipx` are not required:

```bash
curl -fsSL https://forge.172x.ai/install.sh | sh
```

On Windows, save and inspect the PowerShell installer before running it:

```powershell
irm https://forge.172x.ai/install.ps1 | iex
```

See the [distribution contract](docs/DISTRIBUTION.md) for release assets, checksum verification,
and pinned installation.

Install Forge capabilities once for your coding host. This is personal, global installation; it does not
select a language or modify a project:

```bash
agents install codex
# Or choose another host:
agents install claude
agents install gemini
```

To install only the capabilities you want available in your host (replace `codex` with `claude` or `gemini`):

```bash
agents install codex --only principal-architect --only principal-engineer
agents install codex --only principal-infrastructure-architect
agents install codex --only threat-modeling-specialist --only operational-readiness-reviewer
agents install codex --only dev-loop
```

The full library remains the default. A focused workflow includes its participating specialists;
a focused specialist includes its required shared material. Forge writes only its namespaced skills
under the selected host home and never edits host settings.

Remove every global Forge skill later with:

```bash
agents uninstall codex
```

Use `--only CAPABILITY_ID` for one direct capability or `--dry-run` to inspect the removal plan.

When developing 172X Agents itself, refresh the editable CLI and global Codex skills from the
checkout with:

```bash
cd ~/dev/code/172x-agents
agents refresh
```

`agents refresh` must run inside a local 172X Agents checkout (or receive `--source PATH`). It
updates the user-level editable `agents` CLI and then force-refreshes the managed skills under
`$CODEX_HOME/skills/172x-*`. It does not modify the checkout or install project development tools.
Use `agents refresh --dry-run` to inspect the plan. A pre-existing CLI that does not yet include
the command needs one bootstrap run of `uv tool install --editable . --force` from the checkout.

Inside a project, optionally record the local quality contract that Forge should verify:

```bash
agents activate python
agents doctor
```

Activation asks for expected gate tools and, on a Git checkout, initializes the provider, merge, and
reviewer configuration under `.git/172x/config.toml`. It stores the language/gate contract in
ignored `.172x/contexts.toml`; neither location appears in `git status`. 172X Agents never
installs, upgrades, removes, or selects external development tools or package managers. In a
monorepo, activate an explicit package path from the repository root:

```bash
agents activate python --path services/api
```

## What is supported today

The canonical Markdown library is designed to project into native host formats. The implemented
activation and diagnostic support is deliberately narrower:

| Concern | Supported now | Planned, not selectable |
| --- | --- | --- |
| Host | Codex, Claude Code, Gemini CLI | — |
| Language | Python, Rust | C++, Java, C# |
| Source-control provider | Git + GitHub adapter | GitLab, Bitbucket adapters |
| Platform readiness | macOS, Windows | Linux |

Windows passes the platform prerequisite; host, gate, Git, and GitHub CLI probes still determine
readiness. This recognition does not certify end-to-end Windows workflow reliability.

The provider registry currently exposes only the implemented `source_control:github` adapter and
its concrete capabilities. Additional families or adapters belong in the registry only when an
implemented operation exercises their contracts.

Native skill installation and interactive CLI launch are implemented for all three hosts. Workflow
execution requires native independent delegation in the selected session; the coordinator stops
when it is unavailable. Host behavior has not been certified by repeated model runs.

`agents capabilities` reports the same distinction. 172X never presents a planned integration as
installed or working.

## Workflows, not another runtime

172X ships focused, operational roles such as Principal Architect, Principal Infrastructure
Architect, Threat Modeling Specialist, Principal Engineer, QA Engineer, Security Reviewer,
Operational Readiness Reviewer, and Product Specification Specialist. It composes them into four
workflows:

- `dev` — bounded implementation that does not require separate domain-specialist review,
  independent QA, final review, and a human merge decision.
- `dev-loop` — an experimental opt-in loop that can create a branch and provider change request,
  then use the guarded source-control merge path for similarly bounded work only after QA,
  independent approval, and recorded checks pass. GitHub is the first implemented adapter.
- `idea-to-build` — turns documented vision into reviewed design, architecture, implementation,
  specialist review, and verification.
- `idea-to-product` — adds discovery, research, feasibility, and product specification before that
  reviewed build path.

The larger idea workflows conditionally compose preimplementation threat modeling and
infrastructure assessment before design/architecture readiness when those concerns are material.
They conditionally activate operational readiness after QA and specialist review when release
operation or recovery is material. Work that requires any separate domain-specialist review routes
to a larger workflow rather than adding an optional graph to `dev` or `dev-loop`.

The project intentionally does not include a workflow engine, database, scheduler, hosted service,
or bundled MCP server. Provider integrations are narrow, explicit adapters; they do not create a
background runtime or give agents unrestricted credentials.

The Forge badge **172X Reviewed** means the canonical role received editorial review against the
library contract: routing, readiness, method, evidence, handoff, calibration, and authority. It
does not mean repeated-host behavioral validation. Behavioral results require the documented
manual protocol, retained transcripts, and independent scoring and are reported separately.

## Use with Claude Code or Gemini CLI

```bash
agents install claude --only dev
agents --host claude --workflow dev

agents install gemini --only dev
agents --host gemini --workflow dev
```

In Claude Code, invoke `/172x-dev` or `/172x-principal-architect`. In Gemini CLI, ask to activate
`172x-dev` or `172x-principal-architect`; use `/skills list` to inspect discovery. The same canonical
roles, workflows, references, and assets back each host. Codex remains the default when `--host`
is omitted.

Use `agents activate python --host claude` to record a host in local activation, and
`agents doctor --host claude` or `agents list --host claude` to inspect that host. Uninstall with
`agents uninstall claude` or `agents uninstall gemini`; refresh checkout skills with
`agents refresh --host claude` or `agents refresh --host gemini`.

See [host integrations](docs/HOST_INTEGRATIONS.md) for native paths and delegation requirements.

## Use with Codex

The installer creates global Codex skills. In an existing Codex session, open `/skills` and select
an entry such as **172X · Dev**, **172X · Principal Infrastructure Architect**, or **172X · QA
Engineer**. The optional catalog skill also supports text selection:

```text
$172x run dev
$172x use idea-to-build
```

`dev-loop` remains experimental. It has a concrete, fail-closed source-control guard (currently
GitHub) but requires further live validation before it can be treated as fully autonomous. Read the
[experimental status](docs/DEV_LOOP_VALIDATION.md) before opting in.

The standalone **172X · PR Reviewer** can inspect a change and return a local recommendation without
GitHub credentials. If a project opts into the guarded GitHub path, activate its selected Python or
Rust profile (`agents activate python` or `agents activate rust`). Activation asks for the provider,
merge policy, reviewer login, and token environment-name mapping, then stores that non-secret
configuration under `.git/172x/config.toml`. The token itself remains in the environment. This
one-time local setup is required for `dev-loop` and the explicit GitHub review/approval commands;
the configured reviewer list is authoritative and every listed reviewer must approve the exact
pull-request head. See the [CLI contract](docs/CLI.md#github-change-request-guard) for the commands
and configuration shape.

## Documentation

- [Getting started](docs/getting-started.md)
- [Agent catalog](docs/agents.md)
- [Architecture](docs/ARCHITECTURE.md)
- [CLI contract](docs/CLI.md)
- [Host integrations](docs/HOST_INTEGRATIONS.md)
- [Codex integration](docs/CODEX_INTEGRATION.md)
- [Distribution](docs/DISTRIBUTION.md)
- [Experimental status](docs/DEV_LOOP_VALIDATION.md)

## Contributing and governance

172X Agents is distributed under the [MIT License](LICENSE.md). Read
[CONTRIBUTING.md](CONTRIBUTING.md), follow the [Code of Conduct](CODE_OF_CONDUCT.md), report
vulnerabilities through the private process in [SECURITY.md](SECURITY.md), and see
[TRADEMARKS.md](TRADEMARKS.md) for brand-use terms.

Maintainers use the manual, approval-gated [release procedure](RELEASING.md). GitHub Releases are
the primary distribution path; the optional PyPI workflow is manual and never runs on a pull
request or a merge to `main`.
