"""Native projection, isolation, and fail-closed host selection contracts."""

import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from agent_workflows import agents_cli, host_skills
from agent_workflows.agents_cli import create_app
from agent_workflows.host_skills import (
    default_host_home,
    install_host,
    installed_capability_ids,
    launch_host,
    managed_files,
    select_workflow,
    uninstall_host,
    workflow_integration_current,
)
from agent_workflows.library import LibraryError, load_library
from agent_workflows.profiles import (
    SUPPORTED_HOSTS,
    capability_rows,
    default_profile,
    load_profile,
    write_activation,
)

runner = CliRunner()


@pytest.fixture(params=SUPPORTED_HOSTS)
def host(request) -> str:
    return request.param


def isolate_homes(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    monkeypatch.setenv("GEMINI_CLI_HOME", str(tmp_path / "gemini-parent"))


def test_host_native_homes_follow_upstream_environment_semantics(
    monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    assert default_host_home("codex") == tmp_path / "codex"
    assert default_host_home("claude") == tmp_path / "claude"
    assert default_host_home("gemini") == tmp_path / "gemini-parent/.gemini"
    for variable in ("CODEX_HOME", "CLAUDE_CONFIG_DIR", "GEMINI_CLI_HOME"):
        monkeypatch.delenv(variable)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert default_host_home("codex") == tmp_path / ".codex"
    assert default_host_home("claude") == tmp_path / ".claude"
    assert default_host_home("gemini") == tmp_path / ".gemini"


def test_full_projection_preserves_canonical_library_and_closes_support(host: str) -> None:
    files = managed_files(host=host)
    root = Path("skills/172x-agents")
    codex_files = managed_files()
    for kind in ("agents", "workflows"):
        for item in load_library(kind):
            relative = root / "references" / kind / item.relative_path
            assert files[relative] == codex_files[relative]
            assert Path(f"skills/172x-{item.id}/SKILL.md") in files
    for relative, contents in codex_files.items():
        if relative.is_relative_to(root / "references") or relative.is_relative_to(root / "assets"):
            assert files[relative] == contents
    for contents in files.values():
        for path in re.findall(
            r"(?<![a-z0-9_./-])((?:references|assets)/[a-z0-9./-]+\.(?:md|mmd))", contents.decode()
        ):
            assert root / path in files
    if host != "codex":
        assert not any(path.name == "openai.yaml" for path in files)
        for path, contents in files.items():
            if path.name == "SKILL.md":
                assert b"$CODEX_HOME" not in contents
                assert b"Codex" not in contents
        coordinator = files[root / "SKILL.md"]
        assert b"name: 172x-agents\n" in coordinator
        assert b"If required\ndelegation is unavailable or disabled, stop" in coordinator
        assert b"Never substitute coordinator self-review" in coordinator.replace(b"\n", b" ")


@pytest.mark.parametrize("newline", ("\n", "\r\n"), ids=("lf", "crlf"))
def test_coordinator_projection_handles_checkout_newlines(
    host: str, newline: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = (
        ("---\nname: 172x\ndescription: specialist Codex agents\n---\n## Commands\n$172x run dev\n")
        .replace("\n", newline)
        .encode("utf-8")
    )
    requirements = "## Requirements\nIndependent delegation is required.\n"

    def resource_bytes(parts: tuple[str, ...]) -> bytes:
        if parts == ("codex", "SKILL.md"):
            return source
        assert parts == ("hosts", "requirements.md")
        return requirements.replace("\n", newline).encode("utf-8")

    monkeypatch.setattr(host_skills, "_resource_bytes", resource_bytes)

    projected = host_skills._coordinator_skill(host)

    if host == "codex":
        assert projected == source
    else:
        assert b"name: 172x-agents\n" in projected
        assert (requirements + "\n## Commands\n").encode("utf-8") in projected
        assert host_skills.host_name(host).encode("utf-8") in projected
        assert b"Codex" not in projected
        assert b"\r" not in projected


def test_installer_is_dry_run_idempotent_and_isolated(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    home = default_host_home(host)
    assert install_host(home, host=host, dry_run=True)
    assert not home.exists()
    home.mkdir(parents=True)
    settings = home / "settings.json"
    settings.write_text('{"untouched": true}\n')
    unrelated = home / "skills/other/SKILL.md"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("unrelated\n")
    install_host(home, host=host)
    assert all(action == "UNCHANGED" for action, _, _ in install_host(home, host=host))
    assert len(installed_capability_ids(home, host=host)) == 24
    assert settings.read_text() == '{"untouched": true}\n'
    assert unrelated.read_text() == "unrelated\n"
    for other in set(SUPPORTED_HOSTS) - {host}:
        assert not default_host_home(other).exists()


def test_focused_workflow_selection_and_stale_conflicts_are_atomic(
    host: str, tmp_path: Path
) -> None:
    home = tmp_path / host
    install_host(home, host=host)
    stale = home / "skills/172x-discovery-specialist/SKILL.md"
    stale.write_text("local change\n")
    with pytest.raises(LibraryError, match="conflicts"):
        install_host(home, host=host, only=("dev",))
    assert (home / "skills/172x-idea-to-build/SKILL.md").exists()
    unknown = home / "skills/172x-agents/notes.txt"
    unknown.write_text("keep\n")
    install_host(home, host=host, only=("dev",), force=True)
    assert not stale.exists()
    assert unknown.read_text() == "keep\n"
    assert set(installed_capability_ids(home, host=host)) == {
        "dev",
        "principal-engineer",
        "qa-engineer",
        "pr-reviewer",
    }
    assert workflow_integration_current(home, "dev", host=host)
    assert not workflow_integration_current(home, "dev-loop", host=host)
    expected = managed_files(only=("dev",), host=host)
    assert {p.relative_to(home) for p in home.rglob("*") if p.is_file()} == {
        *expected,
        unknown.relative_to(home),
    }


def test_modified_file_conflicts_fail_before_any_write(host: str, tmp_path: Path) -> None:
    home = tmp_path / host
    managed = home / "skills/172x-agents/SKILL.md"
    managed.parent.mkdir(parents=True)
    managed.write_bytes(b"user changes\n")
    original = {
        path.relative_to(home): path.read_bytes() for path in home.rglob("*") if path.is_file()
    }

    for operation in (install_host, uninstall_host):
        with pytest.raises(LibraryError, match="conflicts"):
            operation(home, host=host)
        assert {
            path.relative_to(home): path.read_bytes() for path in home.rglob("*") if path.is_file()
        } == original


def test_symlinks_fail_before_any_write_even_with_force(
    host: str, tmp_path: Path, directory_symlink: Callable[[Path, Path], None]
) -> None:
    home = tmp_path / host
    outside = tmp_path / "outside"
    outside.mkdir()
    root = home / "skills"
    root.mkdir(parents=True)
    directory_symlink(root / "172x-agents", outside)
    for force in (False, True):
        with pytest.raises(LibraryError, match="conflicts"):
            install_host(home, host=host, force=force)
        with pytest.raises(LibraryError, match="conflicts"):
            uninstall_host(home, host=host, force=force)
    assert list(outside.iterdir()) == []
    assert list(root.iterdir()) == [root / "172x-agents"]


def test_uninstall_respects_modified_files_and_unrelated_skills(host: str, tmp_path: Path) -> None:
    home = tmp_path / host
    install_host(home, host=host, only=("principal-architect",))
    direct = home / "skills/172x-principal-architect/SKILL.md"
    assert uninstall_host(home, host=host, dry_run=True)
    assert direct.exists()
    direct.write_text("modified\n")
    with pytest.raises(LibraryError, match="conflicts"):
        uninstall_host(home, host=host)
    assert (home / "skills/172x-agents/SKILL.md").exists()
    unrelated = home / "skills/other/SKILL.md"
    unrelated.parent.mkdir()
    unrelated.write_text("keep\n")
    uninstall_host(home, host=host, force=True)
    assert not direct.exists()
    assert unrelated.read_text() == "keep\n"


def test_workflow_selection_requires_selected_host_complete_dependencies(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    project = tmp_path / "project"
    project.mkdir()
    home = default_host_home(host)
    with pytest.raises(LibraryError, match=f"agents install {host}"):
        select_workflow(project, "dev", host=host)
    assert not (project / ".172x").exists()
    install_host(home, host=host, only=("dev",))
    select_workflow(project, "dev", host=host)
    dependency = home / "skills/172x-agents/references/quality/testing-strategy.md"
    dependency.unlink()
    with pytest.raises(LibraryError, match=f"agents install {host}"):
        select_workflow(project, "dev", host=host)
    assert "dev" not in installed_capability_ids(home, host=host)
    assert (project / ".172x/active-workflow").read_text() == "dev\n"


def test_launch_uses_native_interactive_prompt_and_literal_options(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    calls = []
    monkeypatch.setattr("agent_workflows.host_skills.shutil.which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(
        "agent_workflows.host_skills.subprocess.run",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    options = ("--model", "$(touch should-not-exist); `false`")
    launch_host(tmp_path, "dev", options, host=host)
    arguments = calls[0][0][0]
    assert arguments[:3] == [host, *options]
    assert calls[0][1] == {"cwd": tmp_path, "shell": False, "check": False}
    if host == "gemini":
        assert arguments[3] == "--prompt-interactive"
        assert "172x-dev skill" in arguments[4]
    elif host == "claude":
        assert arguments[3:] == ["/172x-dev"]
    else:
        assert arguments[3].startswith("$172x-dev.")
    monkeypatch.setattr("agent_workflows.host_skills.shutil.which", lambda name: None)
    with pytest.raises(FileNotFoundError, match=f"'{host}' executable"):
        launch_host(tmp_path, "dev", host=host)
    assert len(calls) == 1
    with pytest.raises(LibraryError, match="unknown workflow"):
        launch_host(tmp_path, "untrusted", host=host)


def test_cli_install_activate_select_list_and_uninstall(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    assert runner.invoke(create_app(), ["install", host, "--dry-run"]).exit_code == 0
    assert not default_host_home(host).exists()
    assert runner.invoke(create_app(), ["install", host, "--only", "dev"]).exit_code == 0
    selected = runner.invoke(create_app(), ["--host", host, "--workflow", "dev", "--no-launch"])
    assert selected.exit_code == 0, selected.output
    assert (project / ".172x/active-workflow").read_text() == "dev\n"
    listed = runner.invoke(create_app(), ["list", "--host", host])
    assert listed.exit_code == 0
    assert "yes" in next(
        line for line in listed.output.splitlines() if line.startswith("principal-engineer ")
    )
    activated = runner.invoke(
        create_app(), ["activate", "python", "--host", host, "--gate", "pytest"]
    )
    assert activated.exit_code == 0, activated.output
    assert load_profile(project).host == host
    removed = runner.invoke(create_app(), ["uninstall", host, "--only", "principal-engineer"])
    assert removed.exit_code == 0, removed.output
    assert not (default_host_home(host) / "skills/172x-principal-engineer").exists()


@pytest.mark.parametrize("host", ("claude", "gemini"))
def test_cli_forwards_options_to_selected_host(host: str, monkeypatch, tmp_path: Path) -> None:
    isolate_homes(monkeypatch, tmp_path)
    install_host(default_host_home(host), host=host, only=("dev",))
    calls = []
    monkeypatch.setattr(
        agents_cli, "launch_host", lambda *args, **kwargs: calls.append((args, kwargs))
    )
    result = runner.invoke(
        create_app(),
        ["--model", "example", f"--host={host}", "--target", str(tmp_path), "--workflow=dev"],
    )
    assert result.exit_code == 0, result.output
    assert calls == [((tmp_path, "dev", ("--model", "example")), {"host": host})]


def test_doctor_uses_activation_host_and_rejects_incomplete_active_skill(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    home = default_host_home(host)
    install_host(home, host=host, only=("dev",))
    write_activation(tmp_path, Path("."), default_profile(host=host))
    select_workflow(tmp_path, "dev", host=host)
    monkeypatch.setattr(agents_cli, "prerequisite_rows", lambda target, profile: ())
    monkeypatch.setattr(
        agents_cli.shutil, "which", lambda name: f"/bin/{name}" if name == host else None
    )
    result = runner.invoke(create_app(), ["doctor", "--target", str(tmp_path)])
    assert result.exit_code == 0, result.output
    (home / "skills/172x-dev/SKILL.md").unlink()
    result = runner.invoke(create_app(), ["doctor", "--target", str(tmp_path)])
    assert result.exit_code == 1
    assert f"agents install {host} --only dev" in result.output


@pytest.mark.parametrize("host", ("claude", "gemini"))
def test_refresh_reuses_new_executable_and_correct_native_home(
    host: str, monkeypatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    calls = []

    def run(arguments, **kwargs):
        calls.append((arguments, kwargs))
        return subprocess.CompletedProcess(arguments, 0, "refreshed", "")

    monkeypatch.setattr(agents_cli.subprocess, "run", run)
    executable = tmp_path / "new-cli/agents"
    home = default_host_home(host)
    assert agents_cli._refresh_host_skills(executable, tmp_path, home, host) == "refreshed"
    assert calls[0][0] == [str(executable), "install", host, "--force"]
    env = calls[0][1]["env"]
    assert env["CLAUDE_CONFIG_DIR" if host == "claude" else "GEMINI_CLI_HOME"] == str(
        home if host == "claude" else home.parent
    )
    assert calls[0][1]["shell"] is False


def test_unsupported_hosts_are_rejected_without_writes(tmp_path: Path) -> None:
    with pytest.raises(LibraryError, match="unsupported host"):
        install_host(tmp_path / "absent", host="unknown")
    assert not (tmp_path / "absent").exists()
    result = runner.invoke(
        create_app(), ["--host", "unknown", "--workflow", "dev", "--target", str(tmp_path)]
    )
    assert result.exit_code == 2
    assert not (tmp_path / ".172x").exists()
    assert all(("host", host, "supported") in capability_rows() for host in SUPPORTED_HOSTS)
