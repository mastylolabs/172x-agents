# Backend review: M0 Windows tooling portability v1.0

## Result

**APPROVED for the bounded M0-W1 through M0-W6 source patch.** This is an
independent local backend-review recommendation. No blocking finding or material
unanswered question remains within those criteria. The reviewer did not implement
the patch and changed only this report.

The current raw-byte implementation fingerprint matches both the implementer
handoff and independent QA PASS. QA reports **225 passed, 4 skipped**; all four
skips are actual WinError 1314 symlink-creation denials. Those skipped refusal
assertions remain unverified. This recommendation does not certify native macOS,
a symlink-capable host, packaged releases, native host delegation, or live
provider permissions, and is not a provider approval or merge authorization.

## Review scope

- Role/date: independent 172X Backend Reviewer, 2026-11-27.
- Repository: `C:\Users\zbigniew\dev\code\172x-agents`.
- Branch: `fix/windows-readiness-check`.
- Unchanged HEAD: `4b2cd1aaeffb48eeb8b4e79262546e54b5430ff6`.
- Reviewed artifact: the uncommitted 15-file implementation listed below, with
  SHA-256 `05b8bf0e705b02c7a0e926fa7615285c91babd8f643bc4d69b4fd76f21220a20`.
- Authority: the user's bounded review request, `TODO.md:48` criteria, and
  `TODO.md:84` implementation handoff. The explicit report-only/no-network scope
  controls this review; it does not authorize implementation, dependency changes,
  a new branch, commits, provider actions, or routine gate output writes.
- Same-artifact independent QA: `docs/qa/WINDOWS_PORTABILITY_QA_v1.0.md:5`,
  artifact identity at `:19`, criterion evidence at `:77`, commands at `:92`,
  and supplemental reproductions at `:119`. Its raw file SHA-256 at review entry
  is `4cc3f1633e1f153e6750a3a5e8c9ee910ee6742ef31c94395f3558490f47ce44`.
- Handoff ledger raw SHA-256:
  `73934df679bf54f3bb7af5a42c7336b599f51f9a944f319728d49b9577be106c`.
- Reviewer environment: Windows 11 `Windows-11-10.0.26300-SP0`, existing checkout
  Python 3.12.8, CP1252 preferred encoding, Python UTF-8 mode disabled.

The fingerprint covers exactly these paths:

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

Reproduction of identity: lexicographically sort those relative paths; compute
`SHA256(concat(UTF8(path) + NUL + SHA256(raw_file_bytes).digest()))`. The inner
digest is binary, not its hexadecimal text. `TODO.md`, the QA report, and this
review are excluded from that implementation fingerprint and preserved separately.

Read the installed `172x-backend-reviewer/SKILL.md` and the complete canonical
`C:\Users\zbigniew\.codex\skills\172x-agents\references\agents\quality\backend-reviewer.md`,
plus its required `references/platform/backend-delivery.md`,
`references/quality/review-findings.md`,
`references/common/evidence-and-uncertainty.md`,
`references/common/handoff-envelope.md`, and
`assets/quality/review-report-template.md`. Also read
`references/quality/testing-strategy.md`, the target repository's `AGENTS.md`,
the five initial architecture/CLI/host documents it names, the handoff, QA report,
tool configuration, complete tracked patch, and new symlink fixture. No nested
`AGENTS.md` was found.

Activated delivery concerns are input/error compatibility, readiness versus
provider authorization, managed-file ownership and conflict preflight, deterministic
projection bytes, and the subprocess harness. No persistent schema, migration,
asynchronous execution, retry policy, or new external integration is introduced.

## Acceptance-criteria status

All references below identify the fingerprinted artifact. Reviewer probes are
independent read-only observations; native filesystem/test execution comes from
the identified independent QA report, not from the implementer's gate claims.

| Criterion | Status | Exact source and evidence | Pass condition and disposition |
| --- | --- | --- | --- |
| M0-W1: Windows/macOS readiness without weakening other prerequisites | satisfied | `src/agent_workflows/profiles.py:423`, `:472`, `:477`; `tests/test_profiles.py:204`, `:227`, `:252`, `:278`; `tests/test_cli.py:445`. Reviewer probes accept Windows/Darwin platform rows, reject Linux/FreeBSD/unknown, and separately fail missing Codex, cargo, Git, gh, and repository cases. Capability rows agree. Six documentation-file diffs retain the recognition-versus-certification limit. QA confirms the executed regressions at `WINDOWS_PORTABILITY_QA_v1.0.md:83`. | Windows and macOS pass only the platform row; other probes retain their effect; unsupported platforms fail; capability/documentation statuses agree. Met. Darwin is simulated, not native macOS evidence. The existing advisory reviewer row remains distinct from provider authorization. |
| M0-W2: normalized non-Codex projection with canonical bytes preserved | satisfied | `src/agent_workflows/host_skills.py:56`; `tests/test_host_skills.py:61`, `:91`. Reviewer exercised the actual bundled coordinator and requirements with independently selected LF/CRLF inputs: 12 host/newline combinations. Both non-Codex outputs are identical across variants, contain the delegation guards and embedded normalized requirements, and contain no CR or Codex references. Codex returns the supplied bytes exactly. All 66 canonical reference/asset entries per non-Codex host equal the Codex mapping. QA execution is recorded at `WINDOWS_PORTABILITY_QA_v1.0.md:84`. | Normalize before newline-sensitive substitutions only for generated non-Codex coordinator text; retain canonical sources/support and Codex coordinator bytes. Met. The canonical library has no diff against HEAD. |
| M0-W3: explicit UTF-8 library-fixture reads | satisfied | `tests/test_library.py:151`, `:211`, `:811` and the complete file. Reviewer AST audit finds 17 `read_text` calls, all explicitly UTF-8. After removing only those UTF-8 keyword arguments from both comparison trees, the entire test-module AST equals HEAD; all 246 assertions are retained. QA ran all 27 library tests under CP1252 with UTF-8 mode disabled (`WINDOWS_PORTABILITY_QA_v1.0.md:85`). | Resource reads must not depend on the Windows locale or remove assertion behavior. Met. |
| M0-W4: cross-platform repository-relative path validation and TOML round trips | satisfied | `src/agent_workflows/profiles.py:207`, `:213`, `:237`, `:316`; `tests/test_profiles.py:86`, `:101`, `:121`. Reviewer rejects 8 Windows and 3 POSIX lexical forms and accepts 4 relative forms per flavor. All 8 Windows forms also fail at writer, serializer, and externally supplied TOML reader boundaries. Six serialization/reader round trips retain root, ordinary, quote, backslash, space, and Unicode paths. QA additionally executed actual space/Unicode directories and invalid-path no-write assertions (`WINDOWS_PORTABILITY_QA_v1.0.md:86`). | Reject anchors, drive-relative paths, UNC roots, and traversal before joining/writing; retain valid native relative paths and TOML escaping without creating Windows-invalid quote filenames. Met. POSIX checks are lexical evidence; filesystem containment through symlinked project directories is unchanged and not established here. |
| M0-W5: capability-specific symlink skips plus real ordinary-conflict coverage | satisfied under the explicit capability allowance | `tests/conftest.py:11`; `tests/test_host_skills.py:173`, `:190`, `:208`; `tests/test_codex_install.py:347`, `:375`, `:395`. Fixture attempts real directory-link creation and catches only capability-denial/unsupported cases. Reviewer confirms success, five skip classifications, and identity-preserving propagation of EIO/ENOENT/EEXIST. QA records four actual WinError 1314 skips, while all-host modified-file install/uninstall refusal and preservation cases execute successfully (`WINDOWS_PORTABILITY_QA_v1.0.md:87`). Unchanged guards are at `host_skills.py:351`, `:361`, `:471`, `:541`, `:565`. | Skip only feature-dependent creation failures; leave ordinary conflicts/preservation executable and production force/symlink protections intact. Met. Real symlink refusal, including `--force`, remains unverified on this host; a skip is not a passing refusal assertion. |
| M0-W6: Git sh, child-only PATH, portable argument harness | satisfied | `tests/test_release_tools.py:31`, `:55`, `:73`, `:155`, `:178`, `:199`, `:227`. Reviewer discovers existing Git `usr/bin/sh.exe`, verifies the child PATH is exactly Git `usr/bin`, Git `mingw64/bin`, then inherited PATH, and checks environment override removal and literal argument-list forwarding with a spaced Unicode prefix. Missing Git/candidate environment raises `pytest.fail` after querying only `git`, without WSL fallback. Parent PATH is unchanged. These reviewer child calls are mocked; QA actually ran all 12 release-tool cases and a Git-sh dry-run (`WINDOWS_PORTABILITY_QA_v1.0.md:88`). | Use the existing Git POSIX tools on Windows, native sh discovery elsewhere, forward POSIX-form paths as separate arguments, change only the child environment, and fail rather than skip when shell prerequisites are missing. Met for the scoped harness. Native macOS shell execution and release executables are not certified. |
| Regression boundary and configured source gates | satisfied | Protected-path diff described below is empty. `prerequisites_ok` and provider guards/tests are unchanged. QA records 18 GitHub and 12 provider test passes and all configured source gates on this exact fingerprint (`WINDOWS_PORTABILITY_QA_v1.0.md:89`, `:92`). | Preserve fail-closed provider opt-in, identity, checks, review threads, merge-policy and checked-head behavior; current-artifact independent source gate must pass. Met within mocked-provider/source scope. No live authorization inference is made. |

## Findings

None. There is no reproducible MF, material unanswered Q, or required corrective
action for the bounded criteria. No preference-only refactor is requested.

The code retains the existing public API and version-1 activation schema. The
shared anchor/traversal guard closes the native Windows root/drive-relative join
gap at all three boundaries. Projection normalization occurs after Codex's early
byte-preserving return. Installer conflict planning still completes before writes,
and the added ordinary-conflict test has no dependency on the symlink fixture.
The harness changes test execution plumbing without modifying release installers.

## Reproduction and evidence

### Direct reviewer checks

Read-only Git commands ran with `git --no-optional-locks`: `status --short --branch`,
`rev-parse HEAD`, `diff --stat`, `diff HEAD`, `diff --cached --stat`,
`diff --name-only HEAD`, `diff --check`, and `ls-files -c -o --exclude-standard -z`.
The branch/HEAD matched, the index had no staged diff, and whitespace checking
returned exit 0. The changed implementation set is 14 tracked files plus the new
`tests/conftest.py`; the separately identified ledger and QA report are untracked.

This exact protected-path inspection returned an empty diff:

```powershell
git --no-optional-locks diff HEAD -- src/agent_workflows/github.py src/agent_workflows/providers tests/test_github.py tests/test_providers.py pyproject.toml uv.lock .github/workflows/ci.yml src/agent_workflows/library install.sh install.ps1 scripts
```

Reviewer stdin probes ran through `.\.venv\Scripts\python.exe -B -`, with source
imports confirmed against this checkout and no generated script files. Final
probe commands both exited 0. Inputs and observable pass conditions were:

1. Patch only `host_skills._resource_bytes` for the actual bundled
   `codex/SKILL.md` and `hosts/requirements.md`. Independently choose LF or CRLF
   for each resource, then call `_coordinator_skill` for all three hosts. Require
   12 successful combinations, byte-exact Codex return, identical non-Codex
   outputs across all combinations, required embedded guard text, and no CR.
   Compare every reference/asset entry in each non-Codex `managed_files` mapping
   with Codex: 66 equal entries per host. All observations matched.
2. Mock platform, executable and command probes, and provider lookup with an
   empty synthetic reviewer list so no credentials or provider configuration are
   consulted. Call `prerequisite_rows` and `prerequisites_ok` for Windows,
   Darwin, Linux, FreeBSD, and unknown. Then separately remove Codex, cargo,
   Git, gh, and repository success on Windows. Require the platform and failure
   results in M0-W1, and retain cargo/Git probe calls. All matched.
3. Parse current and HEAD `tests/test_library.py` with `ast`. Require exactly 17
   explicit UTF-8 reads and whole-module structural equivalence after deleting
   only literal UTF-8 read keywords from both trees. Observed: 246 assertions
   retained; no structural change beyond those keywords.
4. Call `_validate_context_path` with `PureWindowsPath` for `\outside`,
   `/outside`, `C:outside`, `C:/outside`, `\\server\share\outside`,
   `../outside`, `a\..\outside`, and `\\?\C:\outside`; require rejection.
   For `PurePosixPath`, reject `/outside`, `../outside`, `a/../outside`.
   For each flavor, accept `.`, `services/api`, `services/spaced api`, and
   `services/\u017c\u00f3\u0142\u0107`. Repeat all eight Windows denials at
   `write_activation`, `contexts_toml`, and `_parse_contexts`. Only the reader's
   input file object is mocked; no real activation file is written. Require six
   serializer/reader round trips for the values described in M0-W4. Observed:
   11 lexical denials, 8 lexical acceptances, 24 native boundary denials, and
   6 round trips, all matching expectations.
5. Load `tests/conftest.py` with `runpy.run_path`, invoke the fixture's
   `__wrapped__()`, and mock only `Path.symlink_to`. Require ordinary success;
   require skips for WinError 1314 and EPERM/EACCES/ENOSYS/ENOTSUP; require the
   original exception to propagate for EIO/ENOENT/EEXIST. All nine cases matched.
   These synthetic checks do not replace QA's actual OS-denial observations or
   demonstrate real-link refusal.
6. Load `tests/test_release_tools.py` through `runpy.run_path` and call
   `installer.__wrapped__()`. The discovered shell is
   `C:\Program Files\Git\usr\bin\sh.exe`. Require exact child PATH ordering,
   absence of the two installer override variables, and unchanged parent PATH.
   Mock `subprocess.run` to check a spaced Unicode `--prefix` is passed as one
   literal argument, script/prefix paths use `as_posix()`, and the child receives
   only the supplied environment. With `which` returning None and candidate
   environment absent in memory, require the Git-sh prerequisite failure and
   exactly one `which('git')` call. All matched. No shell or installer was
   launched by these reviewer probes.

Two initial reviewer probe commands exited 1 because of probe design, and are
preserved here rather than described as product passes: an exact AST comparison
included the intended new UTF-8 keyword inside one assertion; an overbroad
`Path.read_text` mock also replaced bundled language-profile reads. A diagnostic
confirmed 17 UTF-8 reads, 246 assertions on both revisions, and only that expected
assertion-call difference. Restricting AST normalization to the encoding keyword
and mocking only the reader input file corrected the probes. No artifact change
was made to obtain the final results.

### Independent QA gates consumed

These are the QA report's executed results on the verified implementation, not
new full-suite executions by this reviewer:

| Command | Same-artifact independent QA observation |
| --- | --- |
| `uv run --no-sync ruff format --check src tests scripts` | Exit 0; 96 files already formatted |
| `uv run --no-sync ruff check .` | Exit 0; all checks passed |
| `uv run --no-sync mypy` | Exit 0; 13 configured source files checked |
| `uv run --no-sync pytest` | Exit 0; 225 passed, 4 actual WinError 1314 skips; 229 collected |
| `uv run --no-sync mkdocs build --strict` | Exit 0, including a run after QA report creation |
| `git diff --check` | Exit 0 |

QA's focused command at `WINDOWS_PORTABILITY_QA_v1.0.md:100` also reports
130 passed and the same four actual capability skips. Full pytest, builds,
formatters, and cache-producing gates were not repeated during this report-only
review. No `mypy .`, Radon, Forge, executable-build, or installed-wheel pass is
claimed. Earlier baseline FAILs and broader gate limits remain in the untouched
`TODO.md` ledger.

## Non-blocking follow-ups

These are explicit coverage limits for broader claims, not defects or newly
imposed M0 acceptance requirements:

- Capable-host QA owner: execute
  `tests/test_host_skills.py::test_symlinks_fail_before_any_write_even_with_force`
  for all three hosts and
  `tests/test_codex_install.py::test_global_install_refuses_managed_path_symlinks`.
  Before claiming real-link refusal, require four passes with zero skips and
  unchanged outside content, including both force settings in the all-host test.
- Native macOS QA owner: before claiming current-artifact native macOS validation,
  run the configured source gates there and retain platform/environment identity
  and actual symlink outcomes. Simulated Darwin and pure POSIX paths are narrower
  evidence.
- Release owner: before certifying packaged releases, retain current-artifact
  executable build/install and isolated installed-wheel smoke results. The local
  fixture/archive tests and historical coordinator build claims do not supply
  that certification.

## Evidence and uncertainty ledger

### Facts

- The user's request and `TODO.md:52` through `:57` define the bounded criteria,
  including the explicit symlink capability allowance. Same-artifact independent
  QA is available and records a scoped PASS.
- Installed reviewer instructions require an evidence-backed local recommendation
  and preserve independence. No workflow or provider approval is implied.

### Observations

- The branch, full HEAD, 15-file raw-byte fingerprint, implementation scope, and
  QA identity match. The initial raw-file inventory contains 195 files, including
  the existing QA report. A second inventory before report creation found zero
  changed, added, or missing files.
- Independent read-only probes support the material changed boundaries as
  recorded above. The protected paths have no diff; the index is unstaged.
- The sole authored repository addition is this report. Final raw-file comparison
  retains all 195 original files byte-for-byte and the implementation fingerprint.

### Inferences

- The small shared validation change closes the demonstrated native Windows path
  gap consistently without altering the activation schema. Readiness recognition
  does not bypass independent tool or provider checks.
- The code trace, discriminating reviewer probes, and current independent QA PASS
  support APPROVED for the bounded patch. They do not establish the explicitly
  unobserved native-platform, real-link, packaging, or live-provider behavior.

### Assumptions

- No new product-policy or compatibility assumption is needed. The supplied M0
  scope and capability allowance are authoritative; the fingerprint independently
  establishes that the consumed QA covers the current implementation.

### Decisions

- Approve this bounded source artifact locally with no implementation correction
  requested. Retain every coverage limit; do not turn skips into passes or extend
  historical build results to the current patch.
- Preserve the existing branch, worktree, ledger, tests, tools, and QA evidence;
  write only this report through `apply_patch`.

### Unknowns

- Native macOS execution, real symlink refusal on a capable host, standalone and
  wheel installations, repeated host-model delegation, and current live reviewer
  authentication/WRITE permission remain unverified here. The coordinator routes
  any expanded evidence requirement to its platform, release, or provider owner.

## Residual risks

- Actual symlink refusal remains unobserved on this Windows host. Production
  guards are unchanged and four cases skip honestly; capable-host QA owns the
  broader verification before that behavior is advertised as tested.
- Readiness recognition is narrower than full workflow or release reliability.
  Native platform and distribution evidence must retain that distinction.
- Provider tests use mocks. Existing checked-head/identity/opt-in protections
  remain intact, but this review establishes no external credentials or access.

## Handoff envelope

- Receiver/requested action: parent coordinator's independent `pr-reviewer`;
  consume this local backend recommendation with the same-artifact QA report and
  stated evidence limits for final synthesis. No external handoff was performed.
- Artifact/version: `docs/qa/WINDOWS_PORTABILITY_REVIEW_v1.0.md`, branch
  `fix/windows-readiness-check`, HEAD
  `4b2cd1aaeffb48eeb8b4e79262546e54b5430ff6`, and implementation SHA-256
  `05b8bf0e705b02c7a0e926fa7615285c91babd8f643bc4d69b4fd76f21220a20`.
- Acceptance state: M0-W1 through M0-W6 satisfied within the explicit capability
  allowance; no MF, unanswered material Q, or required correction remains.
- Evidence state: independent diff/contract review, raw identity/preservation
  checks, read-only reviewer probes, and current independent QA PASS. Native
  macOS, actual-link refusal, packaging, model behavior, and live-provider state
  remain outside the established evidence.
- Assumptions: no new product assumptions or expanded support guarantees.
- Unresolved decisions: none blocking the scoped recommendation. Coordinator
  owns any later expansion of platform/release/provider evidence requirements.
- Residual risks: the explicit coverage limits above; changed implementation
  bytes invalidate affected QA/review conclusions and require refreshed evidence.
- External-action state: **local recommendation only**. No source, test, TODO,
  dependency, lockfile, credential, Vector, or Git metadata write; no network,
  commit, push, PR/provider approval, merge, release, deployment, or tool install.
  Existing uncommitted work and the QA report are preserved.
