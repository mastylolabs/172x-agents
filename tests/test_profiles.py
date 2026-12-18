import os
from pathlib import Path
from unittest.mock import Mock

import pytest

from agent_workflows.library import LibraryError
from agent_workflows.profiles import (
    CONTEXT_PATH,
    ActivationContext,
    active_gate_commands,
    capability_rows,
    contexts_toml,
    default_profile,
    ensure_activation_is_locally_ignored,
    gate_probe_commands,
    load_contexts,
    load_profile,
    prerequisite_rows,
    prerequisites_ok,
    write_activation,
)


def test_activation_round_trips_as_ignored_local_context(tmp_path: Path) -> None:
    selected = default_profile(gate_tools=("ruff", "pytest"))

    action, path = write_activation(tmp_path, Path("."), selected)

    assert (action, path) == ("CREATE", CONTEXT_PATH)
    assert load_profile(tmp_path) == selected
    assert load_contexts(tmp_path)[0].path == Path(".")
    contents = (tmp_path / CONTEXT_PATH).read_text(encoding="utf-8")
    assert "intentionally ignored by Git" in contents
    assert 'gates = ["ruff", "pytest"]' in contents


def test_legacy_context_without_host_defaults_to_codex(tmp_path: Path) -> None:
    path = tmp_path / CONTEXT_PATH
    path.parent.mkdir()
    path.write_text(
        'version = 1\n[[contexts]]\npath = "."\nlanguage = "python"\ngates = ["pytest"]\n'
    )
    original = path.read_bytes()

    profile = load_profile(tmp_path)

    assert profile.host == "codex"
    assert profile.gate_tools == ("pytest",)
    assert write_activation(tmp_path, Path("."), profile) == ("UNCHANGED", CONTEXT_PATH)
    assert path.read_bytes() == original


@pytest.mark.parametrize("value", ('"unknown"', "42", "[]"))
def test_context_rejects_invalid_host(tmp_path: Path, value: str) -> None:
    path = tmp_path / CONTEXT_PATH
    path.parent.mkdir()
    path.write_text(
        'version = 1\n[[contexts]]\npath = "."\nlanguage = "python"\ngates = ["pytest"]\n'
        f"host = {value}\n"
    )

    with pytest.raises(LibraryError, match="host"):
        load_profile(tmp_path)


def test_activation_supports_explicit_monorepo_project_paths(tmp_path: Path) -> None:
    package = tmp_path / "services" / "api"
    package.mkdir(parents=True)

    write_activation(tmp_path, Path("services/api"), default_profile(gate_tools=("ruff",)))

    assert load_profile(package).gate_tools == ("ruff",)
    with pytest.raises(LibraryError, match="no 172X activation context matches"):
        load_profile(tmp_path)


@pytest.mark.parametrize(
    "relative",
    (
        Path("services/api"),
        Path('services/quote"api'),
        Path(r"services/back\slash"),
    ),
)
def test_activation_toml_round_trips_repository_relative_paths(
    tmp_path: Path, relative: Path
) -> None:
    profile = default_profile(gate_tools=("ruff", "pytest"))
    contexts = (ActivationContext(path=relative, profile=profile),)
    destination = tmp_path / CONTEXT_PATH
    destination.parent.mkdir()

    # Serialization does not require creating names (such as quotes) forbidden by Windows.
    destination.write_bytes(contexts_toml(contexts))

    assert load_contexts(tmp_path) == contexts


@pytest.mark.parametrize("relative", (Path("services/spaced api"), Path("services/żółć")))
def test_activation_round_trips_existing_project_paths(tmp_path: Path, relative: Path) -> None:
    project = tmp_path / relative
    project.mkdir(parents=True)
    profile = default_profile(gate_tools=("ruff", "pytest"))

    write_activation(tmp_path, relative, profile)

    assert load_profile(project) == profile
    assert load_contexts(tmp_path) == (ActivationContext(path=relative, profile=profile),)


@pytest.mark.parametrize(
    "relative",
    (Path("../outside"), Path("/outside"))
    + (
        (Path("C:outside"), Path("C:/outside"), Path(r"\\server\share\outside"))
        if os.name == "nt"
        else ()
    ),
)
def test_activation_still_rejects_traversal_and_absolute_paths(
    tmp_path: Path, relative: Path
) -> None:
    with pytest.raises(LibraryError, match="repository-relative.*must not contain"):
        write_activation(tmp_path, relative, default_profile(gate_tools=("ruff",)))
    assert not (tmp_path / CONTEXT_PATH).exists()

    with pytest.raises(LibraryError, match="repository-relative.*must not contain"):
        contexts_toml((ActivationContext(path=relative, profile=default_profile()),))

    # The reader enforces the same boundary even for externally written activation data.
    destination = tmp_path / CONTEXT_PATH
    destination.parent.mkdir()
    destination.write_text(
        "version = 1\n[[contexts]]\n"
        f"path = '{relative.as_posix()}'\n"
        'language = "python"\ngates = ["ruff"]\n',
        encoding="utf-8",
    )
    with pytest.raises(LibraryError, match="repository-relative.*must not contain"):
        load_contexts(tmp_path)


def test_activation_requires_explicit_force_for_a_changed_context(tmp_path: Path) -> None:
    write_activation(tmp_path, Path("."), default_profile(gate_tools=("ruff",)))

    with pytest.raises(LibraryError, match="rerun with --force"):
        write_activation(tmp_path, Path("."), default_profile(gate_tools=("pytest",)))

    action, _ = write_activation(
        tmp_path, Path("."), default_profile(gate_tools=("pytest",)), force=True
    )
    assert action == "REPLACE"
    assert load_profile(tmp_path).gate_tools == ("pytest",)


def test_activation_adds_only_a_local_git_exclude_entry(monkeypatch, tmp_path: Path) -> None:
    exclude = tmp_path / ".git" / "info" / "exclude"

    monkeypatch.setattr("agent_workflows.profiles.shutil.which", lambda value: "/usr/bin/git")
    monkeypatch.setattr(
        "agent_workflows.profiles.subprocess.run",
        lambda *_args, **_kwargs: type(
            "Result", (), {"returncode": 0, "stdout": ".git/info/exclude\n"}
        )(),
    )

    action, path = ensure_activation_is_locally_ignored(tmp_path) or (None, None)

    assert action == "CREATE"
    assert path == exclude.resolve()
    assert exclude.read_text(encoding="utf-8") == ".172x/\n"


def test_rust_language_profile_is_activatable() -> None:
    profile = default_profile(language="rust")

    assert profile.gate_tools == ("fmt", "clippy", "test")
    assert active_gate_commands(Path("."), profile) == (
        ("cargo", "fmt", "--all", "--", "--check"),
        ("cargo", "clippy", "--all-targets", "--all-features", "--", "-D", "warnings"),
        ("cargo", "test", "--all-targets", "--all-features"),
    )
    assert gate_probe_commands(Path("."), profile) == (
        ("cargo", "fmt", "--version"),
        ("cargo", "clippy", "--version"),
        ("cargo", "test", "--help"),
    )


@pytest.fixture
def prerequisite_probes(monkeypatch: pytest.MonkeyPatch) -> Mock:
    probe = Mock(return_value=(True, "available"))
    monkeypatch.setattr("agent_workflows.profiles.shutil.which", lambda _value: "/usr/bin/tool")
    monkeypatch.setattr("agent_workflows.profiles._command_output", probe)
    monkeypatch.setattr(
        "agent_workflows.providers.registry.source_control_provider",
        Mock(side_effect=LibraryError("no configured test provider")),
    )
    return probe


@pytest.mark.parametrize(
    ("system", "expected"),
    (("Windows", "windows"), ("Darwin", "macos"), ("Linux", "linux")),
)
def test_rust_prerequisites_accept_supported_platforms(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    prerequisite_probes: Mock,
    system: str,
    expected: str,
) -> None:
    monkeypatch.setattr("agent_workflows.profiles.platform.system", lambda: system)

    rows = prerequisite_rows(tmp_path, default_profile(language="rust"))

    assert rows[0] == (
        "Platform",
        True,
        f"detected {expected}; macos, windows, and linux are supported",
    )
    for command in (
        ("cargo", "fmt", "--version"),
        ("cargo", "clippy", "--version"),
        ("cargo", "test", "--help"),
        ("git", "rev-parse", "--is-inside-work-tree"),
    ):
        prerequisite_probes.assert_any_call(tmp_path.resolve(), command)
    assert prerequisites_ok(rows)


@pytest.mark.parametrize("system", ("FreeBSD", ""))
def test_prerequisites_reject_unsupported_platforms(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    prerequisite_probes: Mock,
    system: str,
) -> None:
    monkeypatch.setattr("agent_workflows.profiles.platform.system", lambda: system)

    rows = prerequisite_rows(tmp_path, default_profile(language="rust"))

    assert rows[0][0:2] == ("Platform", False)
    assert not prerequisites_ok(rows)
    assert prerequisite_probes.called


@pytest.mark.parametrize(
    ("missing", "label"),
    (
        ("codex", "Host executable"),
        ("cargo", "Gate tool: test"),
        ("git", "Git executable"),
        ("gh", "GitHub CLI"),
        ("repository", "Git repository"),
    ),
)
def test_windows_prerequisites_still_fail_when_a_tool_or_repository_is_missing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    prerequisite_probes: Mock,
    missing: str,
    label: str,
) -> None:
    monkeypatch.setattr("agent_workflows.profiles.platform.system", lambda: "Windows")
    monkeypatch.setattr(
        "agent_workflows.profiles.shutil.which",
        lambda value: None if value == missing else "/usr/bin/tool",
    )

    def command_output(_target: Path, arguments: tuple[str, ...]) -> tuple[bool, str]:
        failed = arguments[0] == missing or (missing == "repository" and arguments[0] == "git")
        return not failed, ""

    prerequisite_probes.side_effect = command_output

    rows = prerequisite_rows(tmp_path, default_profile(language="rust", gate_tools=("test",)))

    assert rows[0][0:2] == ("Platform", True)
    assert (label, False) in tuple((name, ok) for name, ok, _ in rows)
    assert not prerequisites_ok(rows)


def test_platform_capabilities_match_readiness_support() -> None:
    platforms = tuple(row for row in capability_rows() if row[0] == "platform")

    assert platforms == (
        ("platform", "macos", "supported"),
        ("platform", "windows", "supported"),
        ("platform", "linux", "supported"),
    )


def test_gate_commands_and_probes_use_existing_runner_without_installing(tmp_path: Path) -> None:
    (tmp_path / "uv.lock").write_text("version = 1\n", encoding="utf-8")
    profile = default_profile(gate_tools=("ruff", "pytest"))

    assert active_gate_commands(tmp_path, profile) == (
        ("uv", "run", "--no-sync", "ruff", "check", "."),
        ("uv", "run", "--no-sync", "pytest"),
    )
    assert gate_probe_commands(tmp_path, profile) == (
        ("uv", "run", "--no-sync", "ruff", "--version"),
        ("uv", "run", "--no-sync", "pytest", "--version"),
    )
    assert ("language", "rust", "supported") in capability_rows()
    assert ("language", "typescript", "supported") in capability_rows()
    assert ("language", "go", "supported") in capability_rows()
    assert ("host", "cursor", "supported") in capability_rows()


def test_typescript_profile_recognizes_lockfile_runners_without_installing(tmp_path: Path) -> None:
    profile = default_profile(language="typescript")

    assert profile.gate_tools == ("typecheck", "lint", "test")
    assert active_gate_commands(tmp_path, profile) == (
        ("tsc", "--noEmit"),
        ("eslint", "."),
        ("vitest", "run"),
    )

    (tmp_path / "pnpm-lock.yaml").write_text("lockfileVersion: '9.0'\n", encoding="utf-8")
    assert active_gate_commands(tmp_path, profile)[0] == ("pnpm", "exec", "tsc", "--noEmit")
    assert gate_probe_commands(tmp_path, profile)[0] == ("pnpm", "exec", "tsc", "--version")

    (tmp_path / "pnpm-lock.yaml").unlink()
    (tmp_path / "package-lock.json").write_text("{}\n", encoding="utf-8")
    assert active_gate_commands(tmp_path, profile)[0] == ("npx", "--no-install", "tsc", "--noEmit")

    (tmp_path / "package-lock.json").unlink()
    (tmp_path / "bun.lock").write_text("", encoding="utf-8")
    assert active_gate_commands(tmp_path, profile)[0] == ("bunx", "--no-install", "tsc", "--noEmit")


def test_go_language_profile_is_activatable() -> None:
    profile = default_profile(language="go")

    assert profile.gate_tools == ("vet", "test")
    assert active_gate_commands(Path("."), profile) == (
        ("go", "vet", "./..."),
        ("go", "test", "./..."),
    )
    assert gate_probe_commands(Path("."), profile) == (
        ("go", "version"),
        ("go", "version"),
    )
