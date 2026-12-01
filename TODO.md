# TODO

## Forge homepage hotfix

- [x] Resolve featured specialists by catalog slug and skip unavailable entries.
- [x] Verify the homepage renders against the generated catalog and links to featured profiles.

## Current task: bounded M0 Windows portability remediation

- [x] Preserve the existing Windows readiness implementation and its prior QA evidence.
- [x] Correct CRLF-sensitive non-Codex coordinator projection without changing canonical bytes.
- [x] Read UTF-8 library fixtures explicitly rather than through the host locale.
- [x] Validate rooted Windows activation paths and exercise TOML escaping without invalid filenames.
- [x] Skip only symlink feature fixtures when creation is denied; retain ordinary refusal coverage.
- [x] Run POSIX installer tests with installed Git sh and a child-only tool PATH on Windows.
- [x] Run the prescribed frozen-environment gates and prepare a criterion-mapped handoff.

## Prior task: Windows readiness compatibility

- [x] Accept Windows alongside macOS in prerequisite diagnostics; keep Linux unsupported.
- [x] Preserve host, gate, Git, and GitHub CLI readiness probes.
- [x] Align capabilities, README, and immediate platform documentation without certification claims.
- [x] Add regression coverage for supported/unsupported platforms and missing prerequisites.
- [x] Run available focused and repository checks without dependency or lockfile changes.
- [x] Prepare the uncommitted implementation and evidence limits for independent QA/coordinator.

## Prior verification and QA returns (before portability remediation)

- Focused regressions: 12 passed; formatting, Ruff, configured mypy, and strict MkDocs passed.
- Full pytest: 197 passed, 18 failed on Windows. In-memory baseline comparison reproduced the
  same 18 failures with 187 passed; no tests were skipped or weakened.
- Release tools: 12 passed with existing Git `sh` added only to a child process PATH.
- Broad `mypy .`: 64 errors in existing tests; baseline shadow-file comparison reported 65.
- Radon unavailable (`Failed to spawn: radon; program not found`); no tool installation attempted.
- Independent QA confirmed all scoped criteria and the 12 focused regressions, but returned
  overall FAIL because the full suite still has the same 18 Windows baseline failures.
- Prior coordinator evidence: live Vector diagnostics reported Platform OK and exit 0.
  The old reviewer HTTP 401 finding is stale: the current user reports authentication as
  `172x-reviewer-bot` with WRITE permission. This sidecar has not rechecked live credentials.
- Forge, distribution builds, and isolated installed-wheel CLI smoke checks passed in coordinator
  checks. The existing Forge dependency audit reports two high-severity advisories, outside this fix.
- At that prior QA return, full gate readiness was withheld. No PR review or merge followed.

## Current reproduction

- `uv run --no-sync pytest -q --tb=short`: 197 passed, 18 failed in 15.17s on Windows.
  Failures match the authorized groups: 4 symlink privileges, 2 CRLF projections,
  4 locale-dependent library reads, 2 path assumptions, and 6 missing `sh` harness cases.
- The latest user authorizes remediation of these baseline failures and continued independent
  work after two QA returns. Prior FAIL findings remain recorded; this is implementation work,
  not independent QA or self-approval.

## Change map and acceptance criteria

| Criterion | Implementation and focused evidence | Status / compatibility |
| --- | --- | --- |
| M0-W1: Windows readiness | Existing `profiles.py`, platform regression tests, and immediate docs preserved | satisfied; other prerequisite probes still apply |
| M0-W2: newline-safe projection | Normalize only non-Codex coordinator/embedded requirements before substitutions; LF/CRLF tests for all hosts | satisfied; canonical files and Codex coordinator bytes preserved |
| M0-W3: UTF-8 library reads | Explicit encoding on every library-resource `read_text` in `test_library.py` | satisfied on Windows CP1252 default |
| M0-W4: repository-relative activation | Shared anchor/traversal validation for writer, serializer, and reader; filesystem-free quote round trip, real space/Unicode directories | satisfied; rooted, drive-relative, UNC, and traversal paths rejected |
| M0-W5: truthful symlink capability handling | Real symlink fixture skips only denied/unsupported creation; separate all-host modified-file atomic-refusal coverage | satisfied under the authorized skip allowance; real-link refusal unverified locally (4 WinError 1314 skips) |
| M0-W6: executable POSIX release harness | Existing Git `sh.exe`, child-only utilities PATH, POSIX path arguments, no WSL fallback | satisfied; all 12 release-tool tests passed; no tool/dependency installation |

- Focused command: `uv run --no-sync pytest tests/test_host_skills.py tests/test_codex_install.py tests/test_library.py tests/test_profiles.py tests/test_release_tools.py -q -ra --tb=short`.
  Result: 130 passed, 4 skipped in 13.33s. The only skips are actual WinError 1314 capability failures.
- Initial implementation Ruff run found one unsorted import in the release harness; corrected before
  the final complete gate. No failing observation is reclassified as a pass.

## Final local gate (2026-11-27)

Environment: Windows, Python 3.12.8, pytest 9.1.1, default locale CP1252, existing `.venv`,
Git shell `C:\Program Files\Git\usr\bin\sh.exe`. No global PATH edits or tool installations.

| Exact command | Result |
| --- | --- |
| `uv run --no-sync ruff format src tests scripts` | 4 reformatted, 92 unchanged before final checks |
| `uv run --no-sync ruff format --check src tests scripts` | exit 0; 96 files already formatted |
| `uv run --no-sync ruff check .` | exit 0; all checks passed |
| `uv run --no-sync mypy` | exit 0; no issues in 13 configured source files |
| `uv run --no-sync pytest` | exit 0; 225 passed, 4 skipped in 15.46s; 229 collected |
| `uv run --no-sync mkdocs build --strict` | exit 0; documentation built in 0.28s |
| `git diff --check` | exit 0; no whitespace errors |

All five user-prescribed final gates passed. The four symlink skips are coverage limits, not
passing symlink assertions. The original 18 failures and prior independent QA FAIL remain above.
`mypy .` and Radon were not rerun: they are outside this scoped prescribed gate and their prior
limits remain recorded. No dependency/lockfile change was made to work around them.

## Implementation artifact and handoff

- Receiver: parent coordinator's independent `qa-engineer`; action: verify M0-W1 through M0-W6
  on this working tree, preserving the explicit symlink capability limit. These are engineering
  checks, not an independent QA verdict or approval.
- Repository: `C:\Users\zbigniew\dev\code\172x-agents`; branch:
  `fix/windows-readiness-check`; unchanged HEAD: `4b2cd1aaeffb48eeb8b4e79262546e54b5430ff6`.
- Implementation SHA-256: `05b8bf0e705b02c7a0e926fa7615285c91babd8f643bc4d69b4fd76f21220a20`.
  Algorithm: sort the 15 changed implementation paths below lexicographically, then hash the
  concatenation of each UTF-8 relative path, NUL byte, and its raw SHA-256 file digest. Excludes
  this evolving `TODO.md` ledger; includes the preserved prior readiness patch.
- Files: `CONTRIBUTING.md`, `README.md`, `docs/ARCHITECTURE.md`, `docs/CLI.md`,
  `docs/getting-started.md`, `docs/index.md`, `src/agent_workflows/host_skills.py`,
  `src/agent_workflows/profiles.py`, `tests/conftest.py`, `tests/test_cli.py`,
  `tests/test_codex_install.py`, `tests/test_host_skills.py`, `tests/test_library.py`,
  `tests/test_profiles.py`, `tests/test_release_tools.py`; plus this updated ledger.
- Contracts: no public API, TOML schema, dependency, canonical role/workflow, or provider-guard
  changes. Activation now consistently enforces the existing repository-relative constraint
  for Windows root-relative, drive-relative, and UNC paths. Non-Codex generated coordinator text
  uses LF for deterministic substitutions; canonical library bytes and Codex coordinator bytes
  remain untouched. No migration is required.
- Recovery: reverse only this portability change's hunks and new fixture; preserve the prior
  Windows readiness patch and unrelated user work. Do not reset the shared checkout.
- Limits/risks: real symlink refusal needs a capable host; no macOS host run or live native-host
  delegation certification was performed. Forge/build/wheel evidence above predates this
  remediation and was not rerun or promoted to current-artifact evidence. Prior Forge audit
  advisories remain out of scope. QA owns those independent validation dispositions.
- Assumptions/decisions: use the existing locked local environment and installed Git tools as
  authorized and directly exercised. No unresolved engineering or policy decision remains in
  this bounded scope. Reviewer WRITE authentication is user-reported and was not probed here.
- External-action state: uncommitted local changes only. No GitHub writes, push, approval, merge,
  release, deployment, provider-permission change, Vector edit, or monorepo edit occurred.

## Decisions

- Use the existing `fix/windows-readiness-check` checkout at baseline `4b2cd1a`.
- No changes to credentials, provider guards, global skills, configuration, dependency declarations,
  or the lockfile. The coordinator prepared locked local development/Forge dependencies for checks;
  no global tools were installed.
- No commits, pushes, PRs, merges, releases, or external writes are authorized.
