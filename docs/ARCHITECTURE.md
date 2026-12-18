# Architecture

172X Agents is a Markdown-first library with a typed provider capability layer, not an agent
runtime. The selected host (Codex, Claude Code, Gemini CLI, or Cursor) is the coordinator and executor; the Python package installs global canonical
skills, records an optional local quality contract, selects a workflow, performs diagnostics, and
provides narrow guarded provider operations for `dev-loop`.

## Canonical content

```text
src/agent_workflows/library/
├── agents/{product,design,platform,quality,security}/*.md
├── workflows/*.md
├── references/{common,product,design,platform,quality,security}/*.md
├── assets/{product,design,platform,quality,security,workflows}/*.{md,mmd}
├── evaluations/v1/{README.md,rubric.md,cases/*.toml}
├── codex/SKILL.md
├── hosts/requirements.md
└── profiles/languages/{python,rust,typescript,go}.toml
```

Bundled agent and workflow Markdown is authoritative. Forge installs the bundled coordinator and
direct skills once under the selected host's user home, namespaced as `172x-*`. Python validates the small
canonical contract, but does not parse arbitrary workflow graphs or execute steps. The global
installer does not write custom subagent registrations or a guessed Codex custom-agent TOML location; Codex support for that exact
projection must be verified before it is added.

The direct skill catalog uses only domains with shipped roles: Product, Design, Platform, Quality,
and Security. Agent cores are thin operating contracts: they keep positive and negative routing,
readiness, a numbered specialist method, decisive rules, the deliverable, evidence, calibration,
handoff, and authority close to the role. Shared references provide deeper reusable methods and
selection guidance; assets provide reusable deliverable shapes. They are loaded only when the core
or task activates them, so specialist selection does not imply loading the whole library.

Explicit rooted paths such as `references/platform/change-discipline.md` and
`assets/quality/qa-report-template.md` are both readable links and the focused install dependency
contract. The installer follows those paths transitively, including links from one support file to
another. A full install includes all canonical agent and workflow sources, references, and assets.
A focused agent install includes its direct skill, canonical source, and only that transitive
support closure. A focused workflow additionally includes the selected canonical workflow source
and every participating specialist skill/source. This is a direct deterministic function, not a
manifest format or dependency framework.

Every agent has a scalar frontmatter header and the 12 ordered operational sections. Every workflow
describes its purpose, inputs, participants, flow, feedback loops, human gates, completion criteria,
and escalation behavior. Workflow transitions pass identified artifacts and complete handoff state
without copying specialist procedures. Forge derives both `use when` and `do not use when` from the
labeled canonical routing section; generated catalog JSON is not authored by hand. Its `Contract
reviewed` marker records editorial review against this canonical contract. It is not a claim that a
host model passed repeated behavioral runs.

The idea workflows carry the reviewed build path from product input through parallel UX/UI and
architecture, independent design/architecture readiness, an explicit human build gate,
implementation, independent QA, applicable specialist review, final synthesis, and a human
decision. Threat Modeling Specialist participates after stable product and architecture inputs
when a material security surface is activated. Principal Infrastructure Architect participates
after stable architecture when infrastructure selection is material. Operational Readiness
Reviewer participates after same-artifact QA and specialist review when deployment, migration,
recovery, observability, capacity, quota, dependency, or support concerns are material. These are
prompt contracts and handoffs, not an interpreted optional graph.

## Native host projections

`host_skills.py` contains direct functions for the four concrete hosts, without a host runtime or
adapter hierarchy. `codex.py` preserves the original import API. Installation, conflict preflight,
focused dependency closure, stale-file cleanup, and removal share the same implementation.
Canonical sources and support bytes are identical across hosts; only skill wrappers, catalog
invocation instructions, and native path expressions vary. Codex alone receives `agents/openai.yaml`.
The non-Codex coordinator embeds the bundled `hosts/requirements.md` guidance.

Claude Code uses `~/.claude/skills/172x-*` (`CLAUDE_CONFIG_DIR` overrides `.claude`); Gemini CLI
uses `~/.gemini/skills/172x-*` (`GEMINI_CLI_HOME` overrides the parent of `.gemini`); Cursor uses
`~/.cursor/skills/172x-*` (`CURSOR_CONFIG_DIR` overrides `.cursor`). No host settings,
credentials, or project instruction files are written. Workflow selection checks every selected
skill and dependency before writing local state. Launch invokes `codex`, `claude`, or Cursor's
`agent` CLI with a positional initial prompt, or `gemini --prompt-interactive` with an activation request.

Native skills do not register custom subagent types. The selected host must provide independent
native delegation for workflows; an unavailable capability blocks coordination instead of silently
substituting self-review. Sequential independent delegation is acceptable when parallel execution
is unavailable. Installation and launch verification do not certify model behavior.

## Provider capability layer

The registry separates provider discovery from provider behavior:

```text
ProviderRegistry
└── source_control:github
    ├── RepositoryOperations
    ├── ChangeRequestOperations
    ├── ReviewOperations
    ├── MergeOperations
    └── CapabilityDiscovery
```

The registry contains only concrete providers and capabilities exercised by an implemented
adapter. Capability contracts are typed protocols; a concrete adapter implements only the
operations it actually supports. A large universal provider interface is deliberately not used.
The GitHub adapter is the implemented source-control provider and wraps the existing fail-closed
`gh` operations. A future adapter can use the provider-neutral handoffs, but it must ship working
operations rather than an empty registry entry.

The provider and merge policy are repository-local Git metadata initialized by activating the
selected Python or Rust profile, so activation never makes the working tree dirty:

```toml
[provider]
family = "source_control"
name = "github"

[merge]
base_branch = "main"
method = "squash"
```

The file lives at `.git/172x/config.toml` and is never committed or pushed. A legacy root
`172x.toml` remains a read-only compatibility fallback and is copied into local Git metadata during
activation.

The merge gate compares this policy with live provider capabilities and blocks a method mismatch.
Reviewer credentials remain provider-specific because login and token semantics differ by provider.

## Distribution boundary

GitHub Releases are the source of record for standalone executables. Each release contains
deterministic platform archives, per-archive SHA-256 files, an aggregate `SHA256SUMS`, a versioned
`manifest.json`, and the pinned installer scripts. The installer downloads directly from the
selected GitHub Release and verifies the checksum before writing an executable.

The build environment may use Python and PyInstaller, but those are release-build dependencies only.
The installed `agents` executable contains the CLI and packaged canonical library. Project language
gates remain a separate local activation concern and are never inferred from the installer runtime.

## Evidence, handoffs, and evaluation

The common evidence guide separates facts, observations, inference, assumptions, decisions, and
unknowns and defines contradiction and confidence handling. Material conclusions must identify the
support and its limits. The common handoff envelope carries the receiver/requested action, artifact
identity and version, acceptance-criteria status, evidence state, assumptions, unresolved decisions,
residual risks, and actual human or external-action state. Templates preserve the same distinctions.

Versioned TOML cases cover normal success, incomplete/conflicting inputs, tempting scope expansion,
insufficient evidence, boundary/authority challenges, and handoff completeness for every agent.
Deterministic Python validation checks frontmatter, ordered unique sections, IDs, internal paths,
recipients, fixture schema/category/version coverage, and packaged resources. It does not claim that
a host model followed the prompt. The accompanying protocol requires repeated, recorded host runs
and rubric scoring to evaluate behavior; 172X adds no model API, evaluation service, or agent
runtime. Editorial review and behavioral validation remain separate evidence states.

## Local activation and capabilities

`agents refresh` is the local development synchronization path. It accepts only a checkout whose
`pyproject.toml` project name is `172x-agents`, refreshes the user-level editable CLI through the
existing `uv` executable, and then force-refreshes the selected host's managed skills (`--host`, default `codex`). It does not mutate the
checkout, project dependencies, external development tools, or credentials.

`.172x/contexts.toml` is ignored local activation state shared by doctor, gates, and `dev-loop`:

```text
repository-relative path → host → language → expected gate IDs
```

Activating the selected language also initializes `.git/172x/config.toml` with prompted provider,
merge, and reviewer defaults. Both locations are local to the checkout and do not appear in `git
status`.

The supported hosts are Codex, Claude Code, Gemini CLI, and Cursor. The activatable languages are
Python, Rust, TypeScript, and Go. Supported platforms are macOS and Linux. Other languages,
concrete providers, and Windows are listed as **planned** by `agents capabilities`; the loader
rejects them rather than creating empty adapters or pretending an integration works.

Gates are selected tool IDs from the language profile. Each maps to a safe argument-list command.
Python recognizes an existing `uv` or Poetry runner; TypeScript recognizes an existing `pnpm exec`,
`npx --no-install`, or `bunx --no-install` lockfile runner; Rust and Go use existing `cargo` and
`go` executables directly. 172X never installs tools, writes dependency files, or chooses a package manager.
Repository-specific gate scripts and arbitrary command configuration are deliberately not part of
this release.

## `dev-loop`

`dev-loop` is the experimental, guarded change-request workflow for bounded implementation that
does not require separate domain-specialist review:

```text
Task
  → Brief Author
  → clean-workspace normalization
  → new branch in the current checkout
  → Principal Engineer
  → selected engineering gate (repeat until pass)
  → commit / push / provider change request
  → independent QA Engineer
  → address MF / answer Q / explain any declined NH
  → independent approval (at most two review returns)
  → live provider gate
  → normal merge to main
```

The workflow calls the review unit a *change request* so providers can translate pull requests,
merge requests, or equivalent resources. The GitHub adapter currently operates on pull requests and
obtains their identifier from its own provider action rather than asking the user.

The guard verifies the selected provider's current approval, clean state, passing checks, resolved
threads, target branch, compatible merge policy, and checked head commit immediately before merge.
The provider-specific reviewer list remains the source of truth for independent identities; every
configured reviewer must approve the exact head using the token named by its `token_env` variable.
A repository with no reported provider checks is valid; its configured local engineering gate
remains the workflow evidence. 172X never creates, changes, weakens, or bypasses provider branch
rules. An implementation agent never approves its own work.

There is no hidden run database. Safe recovery comes from visible artifacts: the branch, change request, brief, gate output, and review comments. A new host session inspects those artifacts and resumes only from verified state.

The current prompt-only coordinator does not yet guarantee exactly-once delegation or reliable
bounded completion. Its dispatch and retry rules are fail-closed guidance, not deterministic
runtime behavior. Provider adapters remain separately guarded by the documented explicit opt-in and
live-state checks.

`dev` uses the same bounded-work routing rule without the provider mutation lane. Work requiring
frontend, backend, security, operational, product, UX, architecture, infrastructure, or threat-
modeling specialist review routes to `idea-to-build`, `idea-to-product`, or a reviewed project-owned
workflow. The host follows these Markdown transitions; the CLI does not interpret optional graphs
or execute roles.

## Boundaries

172X does not add a workflow engine, database, scheduler, generic host abstraction, plugin
marketplace, hosted service, credentials, telemetry, or a background process. Provider adapters use
explicit argument-list commands or provider clients only for documented capabilities; the GitHub
adapter uses `gh` with `shell=False` and does not use administrator bypass or auto-merge.
