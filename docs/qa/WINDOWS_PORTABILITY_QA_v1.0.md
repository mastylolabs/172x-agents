# QA evidence report: Windows portability and readiness v1.0

## Result

**PASS for the bounded Windows source patch, M0-W1 through M0-W6.** Independent QA
reproduced the configured source gates: **225 passed, 4 skipped**, with every skip
caused by an actual Windows symlink-creation denial (WinError 1314). A skip is not
evidence that an installer refused a real symlink. That behavior remains unverified
on this host under the user's explicit capability-skip allowance.

This verdict does not certify native macOS execution, a symlink-capable host,
standalone packaging/installations, native host delegation, or live provider access.

## Environment and scope

- QA date: 2026-11-27. Independent QA role; no implementation or test changes made.
- Repository: `C:\Users\zbigniew\dev\code\172x-agents`.
- Branch: `fix/windows-readiness-check`.
- HEAD: `4b2cd1aaeffb48eeb8b4e79262546e54b5430ff6`.
- Current implementation/diff-content SHA-256:
  `05b8bf0e705b02c7a0e926fa7615285c91babd8f643bc4d69b4fd76f21220a20`.
  Independently recomputed; matches the handoff. This identifies uncommitted
  implementation bytes, not just HEAD. Algorithm: sort the 15 paths listed below
  lexicographically and hash the concatenation of each UTF-8 path, NUL, and raw
  SHA-256 file digest. Excludes `TODO.md` and this QA report.
- Initial status: 14 modified tracked files, untracked `TODO.md`, and untracked
  `tests/conftest.py`; no staged changes. Existing work was preserved. A raw
  SHA-256 snapshot of all 194 tracked/nonignored untracked files matched after
  testing, before adding this report. The final comparison also found all 194
  original files unchanged and this report as the sole added file; branch, HEAD,
  and the implementation fingerprint still matched.
- Windows 11 (`Windows-11-10.0.26300-SP0`), `os.name == "nt"`, Python 3.12.8 from
  this checkout's `.venv\Scripts\python.exe`; pytest 9.1.1, Ruff 0.16.2, mypy
  2.3.0, MkDocs 1.6.1. Locale/preferred encoding: CP1252; Python UTF-8 mode: 0.
- Existing Git: `C:\Program Files\Git\cmd\git.EXE`; exercised shell:
  `C:\Program Files\Git\usr\bin\sh.exe`.
- Authority: the user's bounded independent QA request and `TODO.md:48` criteria,
  with the artifact handoff at `TODO.md:84`. The later explicit QA scope controls
  the gate and report-only write boundary. No branch, commit, dependency,
  credential, provider, Vector, or monorepo changes were authorized for this role.

The fingerprint covers exactly:

```text
CONTRIBUTING.md
README.md
docs/ARCHITECTURE.md
docs/CLI.md
docs/getting-started.md
docs/index.md
src/agent_workflows/host_skills.py
src/agent_workflows/profiles.py
tests/conftest.py
tests/test_cli.py
tests/test_codex_install.py
tests/test_host_skills.py
tests/test_library.py
tests/test_profiles.py
tests/test_release_tools.py
```

### Instructions and contracts read before testing

- Installed `172x-qa-engineer/SKILL.md` and canonical
  `C:\Users\zbigniew\.codex\skills\172x-agents\references\agents\quality\qa-engineer.md`
  (version 3).
- Required installed references `references/quality/testing-strategy.md`,
  `references/common/evidence-and-uncertainty.md`,
  `references/common/handoff-envelope.md`, and `assets/quality/qa-report-template.md`.
- Target repository `AGENTS.md`, `README.md`, `docs/ARCHITECTURE.md`, `docs/CLI.md`,
  `docs/CODEX_INTEGRATION.md`, `docs/HOST_INTEGRATIONS.md`, `CONTRIBUTING.md`,
  `TODO.md`, `pyproject.toml`, `.github/workflows/ci.yml`, `.gitignore`, and
  `mkdocs.yml`. No nested `AGENTS.md` was found.
- Read the complete current implementation diff and the new symlink fixture.
  The implementer's recorded outputs were treated as prior claims, not QA runs.

## Acceptance-criteria evidence

All file/line references below identify the fingerprinted implementation.

| Criterion | Status | Independent evidence and observation | Coverage limit |
| --- | --- | --- | --- |
| M0-W1: Windows readiness, honest capabilities, other prerequisite probes retained | satisfied | Full and focused runs executed `tests/test_profiles.py:204`, `:227`, `:252`, `:278` and `tests/test_cli.py:445`. Windows and Darwin pass the platform row; Linux, FreeBSD, and unknown fail. Separate missing Codex, cargo, Git, gh, and repository cases still fail readiness. `profiles.py:423` retains host/gate/Git/gh/reviewer logic. Capability output lists macOS/Windows supported and Linux planned. All six changed documentation files were inspected for the bounded readiness wording. | Darwin is mocked, not a native macOS run. Reviewer availability is advisory in the unchanged `prerequisites_ok`; provider authorization remains a separate guard. |
| M0-W2: newline-safe coordinator projection, canonical byte preservation | satisfied | Six host/newline cases at `tests/test_host_skills.py:91` and full canonical/support comparisons at `:61` passed. Independent stdin Python also used the complete bundled coordinator and requirements in LF and CRLF forms: all six variants passed; Claude/Gemini outputs were byte-identical between newline forms, contained embedded delegation requirements, and had no CR. Codex output exactly equaled each supplied input byte string. `host_skills.py:56` normalizes only the generated non-Codex coordinator and embedded requirements. Canonical library has no diff against HEAD. | Does not execute a model or certify native host delegation. |
| M0-W3: explicit UTF-8 fixture reads under Windows locale | satisfied | All 27 library tests passed on CP1252 with UTF-8 mode disabled. Independent AST inspection found 17 `read_text` calls in `tests/test_library.py`; all explicitly specify `encoding="utf-8"`. Diff inspection confirms assertions were retained and the change is encoding/formatting. | Other locales and native macOS were not run. |
| M0-W4: repository-relative path guard and TOML round trips | satisfied | Five native Windows rejection cases at `tests/test_profiles.py:121` passed at writer, serializer, and externally supplied TOML reader boundaries: traversal, root-relative, drive-relative, drive-absolute, and UNC. Writer rejection creates no activation file. Serialization-only quote/backslash cases at `:86`, actual space/Unicode directories at `:101`, root/monorepo/legacy-host/force cases also passed. Independent pure-path checks rejected 8 Windows and 3 POSIX rooted/traversing forms and accepted 4 relative forms per flavor. Shared validation is at `profiles.py:207`, called by all three boundaries. | PurePosixPath is lexical evidence, not native macOS filesystem evidence. This patch does not add filesystem containment through symlinked project directories. |
| M0-W5: truthful capability skips without weakening ordinary refusal | satisfied under the authorized capability-skip allowance | `tests/conftest.py:11` attempts actual `Path.symlink_to(..., target_is_directory=True)`. Focused run reports exactly four WinError 1314 skips. Independent fixture challenge: success returns normally; WinError 1314 and EPERM/EACCES/ENOSYS/ENOTSUP skip; EIO/ENOENT/EEXIST propagate the original exception (9 checks total). All-host `test_modified_file_conflicts_fail_before_any_write` (`tests/test_host_skills.py:173`) passed separately for install and uninstall. Atomic stale-conflict, force namespacing, unrelated-file, and settings-preservation tests at `:121`, `:143`, `:208` and Codex `:347`, `:375` passed. Existing production symlink checks remain unchanged. | Real symlink refusal, including `--force`, is unverified locally. Four skipped tests do not count as passing that behavior. A capable host is required. |
| M0-W6: executable POSIX release harness with child-only PATH | satisfied | All 12 `tests/test_release_tools.py` cases passed, including pinned/latest dry-runs, invalid/custom version refusal, local checksum-verified installation, archive/manifest checks, and POSIX syntax. Independent harness call used the real Git sh for a pinned dry-run (exit 0); parent PATH was identical before fixture construction and after execution; child PATH equaled exactly Git `usr/bin`, Git `mingw64/bin`, then the original PATH. With Git discovery and environment candidates removed in memory, shell lookup raised `pytest.fail` and did not query `sh` or launch WSL. | Fixture archive/installer tests do not establish release executable or installed-wheel behavior. No tools were installed. |
| Regression boundary: provider guards and dependency/contracts untouched | satisfied | Full run passed 18 GitHub and 12 provider tests. Existing checks exercised opt-in, incompatible merge method, failed checks, unresolved threads, reviewer mapping/identity, stale head, and checked-head merge without admin/auto flags. Exact protected-path diff command below produced no output. Production diff touches only coordinator projection, path validation, and platform readiness/capabilities. `prerequisites_ok` and provider code/tests are unchanged. | Provider calls in tests are mocked. No real credential or permission probe was performed. |
| Required configured source gates on the identified artifact | satisfied | All six prescribed commands exited 0; exact observations below. The 15-file fingerprint and HEAD remained the handoff identity. | mypy covers its configured 13 source files; this is not a claim that `mypy .`, Radon, full distribution CI, or Forge build passed. |

## Commands and direct observations

Commands ran from `C:\Users\zbigniew\dev\code\172x-agents` in the existing
environment, without sync/install/upgrade operations.

| Exact command or inspection | Observed result |
| --- | --- |
| `git status --short`; `git branch --show-current`; `git rev-parse HEAD` | Existing uncommitted implementation/ledger identified; requested branch and full HEAD matched. |
| `uv run --no-sync pytest tests/test_host_skills.py tests/test_codex_install.py tests/test_library.py tests/test_profiles.py tests/test_release_tools.py -q -ra --tb=short` | Exit 0; **130 passed, 4 skipped in 13.30s**. `SKIPPED [4] tests\conftest.py:19: OS denied symlink creation (WinError 1314); enable Developer Mode`. |
| `uv run --no-sync ruff format --check src tests scripts` | Exit 0; `96 files already formatted`. No formatting writes. |
| `uv run --no-sync ruff check .` | Exit 0; `All checks passed!`. |
| `uv run --no-sync mypy` | Exit 0; `Success: no issues found in 13 source files`. |
| `uv run --no-sync pytest` | Exit 0; 229 collected, **225 passed, 4 skipped in 15.43s**. Includes 28 CLI, 27 library, 31 profiles, 18 GitHub, 12 provider, and 12 release-tool cases. |
| `uv run --no-sync mkdocs build --strict` | Exit 0; documentation built in 0.47s. Material printed its upstream MkDocs 2.0 advisory banner; no strict build error occurred. |
| `uv run --no-sync mkdocs build --strict` (after adding the report) | Exit 0; built in 0.28s. An INFO message identifies this QA report as outside the existing navigation; no navigation configuration was changed. |
| `git diff --check` | Exit 0; no output. |
| `git diff HEAD -- src/agent_workflows/github.py src/agent_workflows/providers tests/test_github.py tests/test_providers.py pyproject.toml uv.lock .github/workflows/ci.yml src/agent_workflows/library install.sh install.ps1 scripts` | Exit 0; empty diff. Provider guards/tests, canonical library, dependencies/lockfile, CI, installers, and release scripts are unchanged. |
| `uv run --no-sync python -` (independent stdin checks described below) | Exit 0 for path flavors, actual bundled newline projection, symlink fixture classification, child-PATH/missing-shell harness checks, and AST encoding audit. |
| Raw SHA-256 snapshot comparison through `uv run --no-sync python -` | 194 original tracked/nonignored untracked files compared after all tests; zero changed, added, or missing files before report creation. |
| Final raw-file/fingerprint comparison and `git diff --check` | All 194 original files unchanged; only this report added; fingerprint remains `05b8bf0e705b02c7a0e926fa7615285c91babd8f643bc4d69b4fd76f21220a20`; whitespace check exit 0. |

One exploratory `rg` invocation passed Windows wildcard filenames as literal
arguments and returned OS error 123. It was corrected to search `tests` with
`-g '*github*.py' -g '*provider*.py' -g 'conftest.py'`; this was an inspection
invocation error, not a product/test failure. No failing test or gate was discarded
or rerun until green.

### Supplemental probe reproduction details

The independent stdin checks used standard-library `unittest.mock.patch`,
`runpy.run_path`, and pytest exception assertions; they created no source files.
Their inputs and expected observations were:

1. Call `profiles._validate_context_path` with `PureWindowsPath` for
   `\outside`, `/outside`, `C:outside`, `C:/outside`,
   `\\server\share\outside`, `../outside`, `a\..\outside`, and
   `\\?\C:\outside`; require `LibraryError`. Repeat with `PurePosixPath` for
   `/outside`, `../outside`, `a/../outside`. For each flavor accept `.`,
   `services/api`, `services/spaced api`, and `services/\u017c\u00f3\u0142\u0107`.
   Observed: 11 rejected, 8 accepted.
2. Save `host_skills._resource_bytes`; wrap it so only `("codex", "SKILL.md")`
   and `("hosts", "requirements.md")` convert CRLF to LF and then LF to the
   selected LF/CRLF bytes. Call `_coordinator_skill` for all three hosts.
   Require Codex to equal the supplied source; require non-Codex header rename,
   embedded normalized requirements immediately before `## Commands`, delegation
   guard text, no `Codex`, no CR, and equality between newline variants.
   Observed: six variants passed, canonical source unchanged.
3. Load `tests/conftest.py` with `runpy.run_path`; invoke the fixture's
   `__wrapped__()` to obtain its creator. Mock `Path.symlink_to`: once succeed,
   once raise an `OSError` with `winerror = 1314`, then raise each of
   EPERM/EACCES/ENOSYS/ENOTSUP and EIO/ENOENT/EEXIST. Require skip exceptions
   only for the capability denials and require identity-preserving propagation
   for the last three. Observed: all nine checks passed. Mocked classifications
   supplement, rather than replace, the four real OS-denial observations.
4. Load `tests/test_release_tools.py` using `runpy.run_path`; save only the
   parent PATH for equality comparison (do not print environment values).
   Invoke `installer.__wrapped__()`, verify its exact child prefix, cleared
   `AGENTS_172X_RELEASE_BASE_URL` / `AGENTS_172X_INSTALL_PREFIX`, and unchanged
   parent PATH. Run `--version v0.1.0 --target linux-x64 --dry-run`; require
   exit 0 and the expected archive name. Patch `shutil.which` to return `None`
   and use `patch.dict(os.environ, {}, clear=True)` only within this Python
   process; `_posix_shell()` must fail with the Git-sh prerequisite message,
   and `which` must have been called once with `git`. Restore context and
   require unchanged parent PATH. All checks passed; no WSL or install occurred.
5. Parse `tests/test_library.py` with `ast.parse`. For every `ast.Call` with
   an attribute named `read_text`, require literal keyword `encoding="utf-8"`.
   Observed: all 17 calls passed, alongside the native CP1252 test execution.

## Evidence and uncertainty ledger

### Facts

- The authoritative scope permits actual symlink-capability skips and requires
  all configured source gates, preservation of existing work, report-only edits,
  and no external action. Those limits govern this verdict.
- `TODO.md:22` records earlier independent FAILs and the 18-failure baseline;
  `TODO.md:39` records 197 passed/18 failed, with the five failure groups.
- Reviewer authentication/WRITE access is now user-reported as fixed. The old
  HTTP 401 is historical evidence, not a reproduced current failure.

### Observations

- QA's own focused and full runs match the reported 130/4 and 225/4 outcomes on
  the fingerprinted patch. Real WinError 1314 explains every current skip.
- No ordinary conflict, unrelated-file preservation, release-tool, provider,
  platform, encoding, or path test was skipped. No xfail or broad suite exclusion
  was introduced by the patch.
- Only two production Python files are changed; provider/installer protections
  outside the explicitly identified projection/path/platform changes are intact.
- Tests naturally produced ignored caches, temporary fixtures, and MkDocs `site/`
  output. These are gate outputs, not authored source or dependency changes.

### Inferences

- The original failure groups have scoped dispositions: CRLF/locale/path/harness
  cases now execute successfully; unavailable symlink capability is honestly
  reported. This supports the bounded PASS, not certification of skipped behavior.
- Passing mocked Darwin/platform and pure POSIX lexical cases reduces regression
  risk but cannot establish a native macOS result.

### Assumptions

- No new product-policy assumptions were needed. Apply the user's existing
  explicit skip allowance and source-gate scope. Any later expansion to release
  certification requires evidence from its owning coordinator/release engineer.

### Decisions

- Keep the inherited checkout, branch, implementation, tests, TODO, lockfile, and
  tool environment intact. Create this report with `apply_patch` only.
- Use the exact scoped gate (`mypy` configuration, not `mypy .`). Do not install
  Radon or dependencies, run Forge/package builds, or change the artifact to
  manufacture availability. No failure required an implementation return.

### Unknowns

- Native macOS behavior, real symlink refusal on a capable host, standalone
  executable builds, isolated wheel smoke tests, and native host delegation were
  not exercised here. Receiver: coordinator/release or capable-host QA owner.
- Live reviewer identity/WRITE access was deliberately not probed; no token or
  credential value was read out or printed. Local mocked provider tests do not
  confirm that external state. Receiver: provider owner if later required.
- Prior Forge/build/wheel evidence, broad `mypy .` findings, unavailable Radon,
  and Forge advisory findings remain historical/outside this scoped source gate;
  none is promoted to a current-artifact pass or silently erased.

## Failures and bounded fix requests

None for the applicable bounded criteria. No implementation fix is requested.
Before claiming real symlink refusal, run the four named symlink cases on a
capable host and retain a zero-skip result. Before claiming native macOS or
packaged-release readiness, obtain those separate current-artifact gate results.

## Residual risks

- Real-link safety remains unobserved locally despite unchanged production guards
  and honest fixture behavior. A capable-host QA owner must close that coverage.
- Source compatibility evidence is narrower than native macOS/release/host-model
  certification. Coordinator owns those separate evidence requirements.
- This report is a local QA result, not a provider approval or authorization to
  publish, merge, or bypass any provider rule.

## Handoff envelope

- Receiver: parent coordinator's independent `pr-reviewer`; requested action:
  review the exact identified uncommitted patch using this QA evidence and retain
  every stated coverage limit. The coordinator routes the report; QA performed
  no provider submission or external handoff action.
- Artifact/version: this `WINDOWS_PORTABILITY_QA_v1.0.md`, requested branch/HEAD,
  and the 15-file SHA-256 recorded above. The QA report is excluded from the
  implementation fingerprint.
- Acceptance state: M0-W1 through M0-W6 and configured source gates satisfied
  within the explicit capability allowance; native macOS, capable-host symlink
  refusal, packaging, live provider access, and host execution remain unverified.
- Evidence state: independently executed commands, diff/contract inspections,
  supplemental boundary checks, current fingerprint, and raw-file preservation.
  Prior baseline FAILs remain recorded in the untouched TODO ledger.
- Assumptions: no new product assumptions; existing authorized bounded scope.
- Unresolved decisions: none blocking this scoped verdict. Coordinator owns any
  later expansion of platform/release certification.
- Residual risks: unavailable real-link/native-platform/release/live-host evidence
  as described above; do not translate a skipped assertion into a pass.
- External-action state: **local QA only**. No commit, push, merge, PR/provider
  write, approval, release, deployment, credential probe, dependency operation,
  Vector action, or monorepo edit. The only authored repository addition is this
  report; existing uncommitted changes are preserved.
