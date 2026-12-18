"""Native projection, Antigravity/Claude/Codex/portable isolation, and host selection contracts."""

import re
from collections.abc import Callable
from pathlib import Path

import pytest
from typer.testing import CliRunner

from agent_workflows import agents_cli, host_skills
from agent_workflows.agents_cli import create_app
from agent_workflows.host_skills import (
    default_host_home,
    host_executable,
    install_host,
    install_portable,
    installed_capability_ids,
    launch_host,
    managed_files,
    portable_managed_files,
    select_workflow,
    uninstall_host,
    workflow_integration_current,
)
from agent_workflows.library import LibraryError, load_library
from agent_workflows.profiles import SUPPORTED_HOSTS, load_profile

runner = CliRunner()


@pytest.fixture(params=SUPPORTED_HOSTS)
def host(request: pytest.FixtureRequest) -> str:
    return str(request.param)


def isolate_homes(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))
    monkeypatch.setenv("ANTIGRAVITY_HOME", str(tmp_path / "antigravity"))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / "claude"))
    monkeypatch.setenv("GEMINI_CLI_HOME", str(tmp_path / "gemini-parent"))
    monkeypatch.setenv("CURSOR_CONFIG_DIR", str(tmp_path / "cursor"))


def test_host_native_homes_follow_upstream_environment_semantics(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    assert default_host_home("codex") == tmp_path / "codex"
    assert default_host_home("antigravity") == tmp_path / "antigravity"
    assert default_host_home("claude") == tmp_path / "claude"
    assert default_host_home("gemini") == tmp_path / "gemini-parent/.gemini"
    assert default_host_home("cursor") == tmp_path / "cursor"
    for variable in (
        "CODEX_HOME",
        "ANTIGRAVITY_HOME",
        "CLAUDE_CONFIG_DIR",
        "GEMINI_CLI_HOME",
        "CURSOR_CONFIG_DIR",
    ):
        monkeypatch.delenv(variable)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert default_host_home("codex") == tmp_path / ".codex"
    assert default_host_home("antigravity") == tmp_path / ".gemini/config"
    assert default_host_home("claude") == tmp_path / ".claude"
    assert default_host_home("gemini") == tmp_path / ".gemini"
    assert default_host_home("cursor") == tmp_path / ".cursor"


def test_full_projection_preserves_canonical_library_and_uses_portable_relative_links(
    host: str,
) -> None:
    files = managed_files(host=host)
    root = Path("skills/172x-agents")
    codex_files = managed_files()
    for kind in ("agents", "workflows"):
        for item in load_library(kind):
            relative = root / "references" / kind / item.relative_path
            assert files[relative] == codex_files[relative]
            assert Path(f"skills/172x-{item.id}/SKILL.md") in files
    for path, contents in files.items():
        if path.name == "SKILL.md":
            assert b"$CODEX_HOME" not in contents
    for contents in files.values():
        for path in re.findall(
            r"(?<![a-z0-9_./-])((?:references|assets)/[a-z0-9./-]+\.(?:md|mmd))", contents.decode()
        ):
            assert root / path in files
    if host == "claude":
        for agent in load_library("agents"):
            subagent = files[Path(f"agents/172x-{agent.id}.md")].decode("utf-8")
            assert f"name: 172x-{agent.id}" in subagent
            assert "model: " in subagent
    else:
        assert not any(path.parts[0] == "agents" for path in files)
    if host != "codex":
        assert not any(path.name == "openai.yaml" for path in files)
        coordinator = files[root / "SKILL.md"]
        assert b"name: 172x-agents\n" in coordinator
        assert b"Google Antigravity" in coordinator


def test_portable_workspace_export_uses_dot_agents_skills_layout(tmp_path: Path) -> None:
    workspace = tmp_path / "workspace"
    plan = install_portable(workspace, only=("fast",))

    assert plan
    assert (workspace / ".agents/skills/172x-agents/SKILL.md").is_file()
    assert (workspace / ".agents/skills/172x-fast/SKILL.md").is_file()
    assert (workspace / ".agents/skills/172x-engineer/SKILL.md").is_file()
    assert (workspace / ".agents/skills/172x-verifier/SKILL.md").is_file()
    assert not (workspace / ".agents/skills/172x-product").exists()
    assert not any(path.name == "openai.yaml" for path in portable_managed_files(only=("fast",)))

    cli_result = runner.invoke(
        create_app(), ["install", "portable", "--target", str(workspace), "--only", "fast"]
    )
    assert cli_result.exit_code == 0, cli_result.output
    assert "UNCHANGED" in cli_result.output


@pytest.mark.parametrize("newline", ("\n", "\r\n"), ids=("lf", "crlf"))
def test_coordinator_projection_handles_checkout_newlines(
    host: str, newline: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    source = (
        ("---\nname: 172x\ndescription: Lean workflows\n---\n## Commands\n- `list`\n")
        .replace("\n", newline)
        .encode("utf-8")
    )
    requirements = "## Host requirements\nIndependent delegation is required.\n"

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
        assert b"\r" not in projected


def test_installer_is_dry_run_idempotent_and_isolated(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    home = default_host_home(host)
    assert install_host(home, host=host, dry_run=True)
    assert not home.exists()
    home.mkdir(parents=True)
    settings = home / "settings.json"
    settings.write_text('{"untouched": true}\n', encoding="utf-8")
    unrelated = home / "skills/other/SKILL.md"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("unrelated\n", encoding="utf-8")
    install_host(home, host=host)
    assert all(action == "UNCHANGED" for action, _, _ in install_host(home, host=host))
    assert len(installed_capability_ids(home, host=host)) == 14
    assert settings.read_text(encoding="utf-8") == '{"untouched": true}\n'
    assert unrelated.read_text(encoding="utf-8") == "unrelated\n"
    for other in set(SUPPORTED_HOSTS) - {host}:
        assert not default_host_home(other).exists()


def test_focused_workflow_selection_and_stale_conflicts_are_atomic(
    host: str, tmp_path: Path
) -> None:
    home = tmp_path / host
    install_host(home, host=host)
    stale = home / "skills/172x-codebase-auditor/SKILL.md"
    stale.write_text("local change\n", encoding="utf-8")
    with pytest.raises(LibraryError, match="conflicts"):
        install_host(home, host=host, only=("fast",))
    assert (home / "skills/172x-product/SKILL.md").exists()
    unknown = home / "skills/172x-agents/notes.txt"
    unknown.write_text("keep\n", encoding="utf-8")
    install_host(home, host=host, only=("fast",), force=True)
    assert not stale.exists()
    assert unknown.read_text(encoding="utf-8") == "keep\n"
    assert set(installed_capability_ids(home, host=host)) == {"fast", "engineer", "verifier"}
    assert workflow_integration_current(home, "fast", host=host)
    assert not workflow_integration_current(home, "product", host=host)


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
    install_host(home, host=host, only=("system-architect",))
    direct = home / "skills/172x-system-architect/SKILL.md"
    assert uninstall_host(home, host=host, dry_run=True)
    assert direct.exists()
    direct.write_text("modified\n", encoding="utf-8")
    with pytest.raises(LibraryError, match="conflicts"):
        uninstall_host(home, host=host)
    assert (home / "skills/172x-agents/SKILL.md").exists()
    unrelated = home / "skills/other/SKILL.md"
    unrelated.parent.mkdir()
    unrelated.write_text("keep\n", encoding="utf-8")
    uninstall_host(home, host=host, force=True)
    assert not direct.exists()
    assert unrelated.read_text(encoding="utf-8") == "keep\n"


def test_workflow_selection_requires_selected_host_complete_dependencies(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    project = tmp_path / "project"
    project.mkdir()
    home = default_host_home(host)
    with pytest.raises(LibraryError, match=f"agents install {host}"):
        select_workflow(project, "fast", host=host)
    assert not (project / ".172x").exists()
    install_host(home, host=host, only=("fast",))
    select_workflow(project, "fast", host=host)
    dependency = home / "skills/172x-agents/references/quality/verification-and-ops.md"
    dependency.unlink()
    with pytest.raises(LibraryError, match=f"agents install {host}"):
        select_workflow(project, "fast", host=host)
    assert "fast" not in installed_capability_ids(home, host=host)
    assert (project / ".172x/active-workflow").read_text(encoding="utf-8") == "fast\n"


def test_launch_uses_native_interactive_prompt_and_literal_options(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    calls: list[tuple[tuple[object, ...], dict[str, object]]] = []
    monkeypatch.setattr("agent_workflows.host_skills.shutil.which", lambda name: f"/bin/{name}")
    monkeypatch.setattr(
        "agent_workflows.host_skills.subprocess.run",
        lambda *args, **kwargs: calls.append((args, kwargs)),
    )
    options = ("--model", "$(touch should-not-exist); `false`")
    launch_host(tmp_path, "dev", options, host=host)
    arguments = calls[0][0][0]
    expected_bin = host_executable(host)
    assert arguments[:3] == [expected_bin, *options]
    assert calls[0][1] == {"cwd": tmp_path, "shell": False, "check": False}
    if host == "gemini":
        assert arguments[3] == "--prompt-interactive"
        assert "172x-dev skill" in arguments[4]
    elif host in {"claude", "cursor"}:
        assert arguments[3:] == ["/172x-dev"]
    elif host == "antigravity":
        assert "172x-dev skill" in arguments[3]
    else:
        assert arguments[3].startswith("$172x-dev.")
    monkeypatch.setattr("agent_workflows.host_skills.shutil.which", lambda name: None)
    with pytest.raises(FileNotFoundError, match=f"'{expected_bin}' executable"):
        launch_host(tmp_path, "dev", host=host)
    assert len(calls) == 1
    with pytest.raises(LibraryError, match="unknown workflow"):
        launch_host(tmp_path, "untrusted", host=host)


def test_cli_install_activate_select_list_and_uninstall(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    project = tmp_path / "project"
    project.mkdir()
    monkeypatch.chdir(project)
    assert runner.invoke(create_app(), ["install", host, "--dry-run"]).exit_code == 0
    assert not default_host_home(host).exists()
    assert runner.invoke(create_app(), ["install", host, "--only", "fast"]).exit_code == 0
    selected = runner.invoke(create_app(), ["--host", host, "--workflow", "fast", "--no-launch"])
    assert selected.exit_code == 0, selected.output
    assert (project / ".172x/active-workflow").read_text(encoding="utf-8") == "fast\n"
    listed = runner.invoke(create_app(), ["list", "--host", host])
    assert listed.exit_code == 0
    assert "yes" in next(
        line for line in listed.output.splitlines() if line.startswith("engineer ")
    )
    activated = runner.invoke(
        create_app(), ["activate", "python", "--host", host, "--gate", "pytest"]
    )
    assert activated.exit_code == 0, activated.output
    assert load_profile(project).host == host
    removed = runner.invoke(create_app(), ["uninstall", host, "--only", "engineer"])
    assert removed.exit_code == 0, removed.output
    assert not (default_host_home(host) / "skills/172x-engineer").exists()


@pytest.mark.parametrize("host", ("antigravity", "claude", "gemini", "cursor"))
def test_cli_forwards_options_to_selected_host(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    install_host(default_host_home(host), host=host, only=("fast",))
    calls: list[tuple[tuple[object, ...], dict[str, object]]] = []
    monkeypatch.setattr(
        agents_cli, "launch_host", lambda *args, **kwargs: calls.append((args, kwargs))
    )
    result = runner.invoke(
        create_app(),
        ["--model", "example", f"--host={host}", "--target", str(tmp_path), "--workflow=fast"],
    )
    assert result.exit_code == 0, result.output
    assert calls == [((tmp_path, "fast", ("--model", "example")), {"host": host})]


def test_doctor_uses_activation_host_and_rejects_incomplete_active_skill(
    host: str, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    isolate_homes(monkeypatch, tmp_path)
    project = tmp_path / "project"
    project.mkdir()
    home = default_host_home(host)
    install_host(home, host=host, only=("fast",))
    select_workflow(project, "fast", host=host)
    monkeypatch.chdir(project)
    assert (
        runner.invoke(
            create_app(), ["activate", "python", "--host", host, "--gate", "pytest"]
        ).exit_code
        == 0
    )
    monkeypatch.setattr(
        agents_cli,
        "prerequisite_rows",
        lambda _target, _profile: (("Gate tool: pytest", True, "pytest --version"),),
    )
    monkeypatch.setattr("agent_workflows.agents_cli.shutil.which", lambda _name: "/usr/bin/host")

    healthy = runner.invoke(create_app(), ["doctor", "--target", str(project)])
    assert healthy.exit_code == 0, healthy.output

    (home / "skills/172x-engineer/SKILL.md").unlink()
    broken = runner.invoke(create_app(), ["doctor", "--target", str(project)])
    assert broken.exit_code == 1
    assert "MISSING OR OUTDATED" in broken.output
