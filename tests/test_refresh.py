"""Windows and cross-platform regression tests for safe CLI self-refresh."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path
from types import SimpleNamespace

import pytest
from typer.testing import CliRunner

from agent_workflows import agents_cli, refresh
from agent_workflows.agents_cli import create_app
from agent_workflows.library import LibraryError

runner = CliRunner()


def _create_checkout(root: Path) -> Path:
    checkout = root / "172x-agents"
    script_dir = checkout / "src" / "agent_workflows"
    script_dir.mkdir(parents=True)
    (checkout / "pyproject.toml").write_text(
        "[project]\nname = '172x-agents'\n",
        encoding="utf-8",
    )
    (script_dir / "refresh.py").write_text("# stdlib worker\n", encoding="utf-8")
    return checkout


def _seed_tool_install(
    tmp_path: Path,
    *,
    windows_layout: bool = True,
) -> tuple[refresh.ToolLocations, dict[Path, str]]:
    tool_dir = tmp_path / "uv-tools"
    bin_dir = tmp_path / "uv-bin"
    env_dir = tool_dir / "172x-agents"
    if windows_layout:
        files = {
            env_dir / "Scripts" / "python.exe": "python-binary-v1",
            env_dir / "Scripts" / "agents.exe": "agents-env-v1",
            env_dir / "Lib" / "site-packages" / "typer" / "__init__.py": "typer-v1",
            env_dir / "Lib" / "site-packages" / "agent_workflows" / "__init__.py": "aw-v1",
            bin_dir / "agents.exe": "agents-shim-v1",
            bin_dir / "172x-agents.exe": "172x-agents-shim-v1",
        }
    else:
        files = {
            env_dir / "bin" / "python": "python-binary-v1",
            env_dir / "lib" / "python3.12" / "site-packages" / "typer" / "__init__.py": "typer-v1",
            bin_dir / "agents": "#!/bin/sh\necho v1\n",
        }
    for path, content in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    locations = refresh.ToolLocations(uv="uv", tool_dir=tool_dir, bin_dir=bin_dir)
    return locations, files


def test_is_self_refresh_detects_windows_and_posix_uv_tool_processes(tmp_path: Path) -> None:
    locations, _ = _seed_tool_install(tmp_path, windows_layout=True)

    assert refresh.is_self_refresh(
        locations,
        current_prefix=locations.env_dir,
        current_executable=locations.env_dir / "Scripts" / "python.exe",
        current_argv0=str(locations.bin_dir / "agents.exe"),
    )
    assert refresh.is_self_refresh(
        locations,
        current_prefix=tmp_path / "other-venv",
        current_executable=tmp_path / "other-venv" / "Scripts" / "python.exe",
        current_argv0=str(locations.bin_dir / "agents.exe"),
    )
    assert refresh.is_self_refresh(
        locations,
        current_prefix=locations.env_dir,
        current_executable=locations.env_dir / "bin" / "python",
        current_argv0="",
    )
    assert not refresh.is_self_refresh(
        locations,
        current_prefix=tmp_path / "repo" / ".venv",
        current_executable=tmp_path / "repo" / ".venv" / "Scripts" / "python.exe",
        current_argv0=str(tmp_path / "repo" / ".venv" / "Scripts" / "agents.exe"),
    )


def test_resolve_installed_executable_handles_windows_exe_and_posix_names(tmp_path: Path) -> None:
    win_bin = tmp_path / "win-bin"
    win_bin.mkdir()
    win_exe = win_bin / "agents.exe"
    win_exe.write_text("MZ", encoding="utf-8")

    posix_bin = tmp_path / "posix-bin"
    posix_bin.mkdir()
    posix_exe = posix_bin / "agents"
    posix_exe.write_text("#!/bin/sh\n", encoding="utf-8")
    posix_exe.chmod(0o755)

    assert refresh.resolve_installed_executable(win_bin, is_windows=True) == win_exe
    assert refresh.resolve_installed_executable(posix_bin, is_windows=False) == posix_exe
    with pytest.raises(refresh.RefreshError, match="agents.exe"):
        refresh.resolve_installed_executable(tmp_path / "empty", is_windows=True)


def test_refresh_editable_cli_refuses_in_place_self_replacement(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, _ = _seed_tool_install(tmp_path, windows_layout=True)
    uv_install_called = False

    def fail_if_called(*_args: object, **_kwargs: object) -> None:
        nonlocal uv_install_called
        uv_install_called = True
        raise AssertionError("uv tool install must never run synchronously on active self-refresh")

    monkeypatch.setattr(agents_cli, "resolve_tool_locations", lambda _source: locations)
    monkeypatch.setattr(agents_cli, "is_self_refresh", lambda _locations: True)
    monkeypatch.setattr(refresh.subprocess, "run", fail_if_called)

    with pytest.raises(LibraryError, match="while its executable is running"):
        agents_cli._refresh_editable_cli(checkout)

    assert uv_install_called is False


def test_install_editable_restores_previous_installation_after_windows_lock_failure(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, seeded_files = _seed_tool_install(tmp_path, windows_layout=True)

    def simulate_partial_windows_lock_failure(
        arguments: list[str],
        *,
        cwd: Path,
        shell: bool,
        check: bool,
        capture_output: bool,
        text: bool,
    ) -> subprocess.CompletedProcess[str]:
        assert arguments == ["uv", "tool", "install", "--editable", str(checkout), "--force"]
        assert cwd == checkout
        assert shell is False
        assert check is False
        assert capture_output is True
        assert text is True
        # Simulate uv partially deleting dependencies and shim before hitting a locked file.
        shutil.rmtree(locations.env_dir / "Lib" / "site-packages" / "typer")
        (locations.bin_dir / "agents.exe").unlink()
        (
            locations.env_dir / "Lib" / "site-packages" / "agent_workflows" / "__init__.py"
        ).write_text(
            "corrupted-partial",
            encoding="utf-8",
        )
        return subprocess.CompletedProcess(
            arguments,
            1,
            "",
            "error: failed to remove file `Scripts\\python.exe`: Access is denied. (os error 5)\n",
        )

    monkeypatch.setattr(refresh.subprocess, "run", simulate_partial_windows_lock_failure)

    with pytest.raises(refresh.RefreshError) as exc_info:
        refresh.install_editable_with_recovery(checkout, locations)

    message = str(exc_info.value)
    assert "Access is denied" in message
    assert "Previous working installation was restored." in message
    for path, expected_content in seeded_files.items():
        assert path.is_file(), f"missing restored file: {path}"
        assert path.read_text(encoding="utf-8") == expected_content
    leftover_backups = list(locations.tool_dir.glob(".172x-agents-backup-*"))
    assert leftover_backups == []


def test_install_editable_restores_previous_installation_when_executable_missing(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, seeded_files = _seed_tool_install(tmp_path, windows_layout=True)

    def simulate_missing_shim(
        arguments: list[str],
        **_kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        (locations.bin_dir / "agents.exe").unlink()
        return subprocess.CompletedProcess(arguments, 0, "", "")

    monkeypatch.setattr(refresh.subprocess, "run", simulate_missing_shim)

    with pytest.raises(refresh.RefreshError, match="Previous working installation was restored"):
        refresh.install_editable_with_recovery(checkout, locations)

    for path, expected_content in seeded_files.items():
        assert path.is_file()
        assert path.read_text(encoding="utf-8") == expected_content


def test_install_editable_succeeds_and_cleans_up_backup_directory(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    is_windows = os.name == "nt"
    locations, _ = _seed_tool_install(tmp_path, windows_layout=is_windows)
    shim_name = "agents.exe" if is_windows else "agents"

    def simulate_success(
        arguments: list[str],
        **_kwargs: object,
    ) -> subprocess.CompletedProcess[str]:
        shim = locations.bin_dir / shim_name
        shim.write_text("agents-shim-v2", encoding="utf-8")
        shim.chmod(0o755)
        return subprocess.CompletedProcess(arguments, 0, "Installed 172x-agents\n", "")

    monkeypatch.setattr(refresh.subprocess, "run", simulate_success)

    executable = refresh.install_editable_with_recovery(checkout, locations)

    assert executable == locations.bin_dir / shim_name
    assert executable.read_text(encoding="utf-8") == "agents-shim-v2"
    assert list(locations.tool_dir.glob(".172x-agents-backup-*")) == []


def test_find_external_python_never_returns_target_tool_environment(tmp_path: Path) -> None:
    locations, _ = _seed_tool_install(tmp_path, windows_layout=True)

    external_python = refresh.find_external_python(locations)

    assert external_python.is_file()
    assert not refresh._is_within(external_python, locations.env_dir)


def _assert_detached_popen_kwargs(kwargs: dict[str, object], checkout: Path) -> None:
    assert kwargs["cwd"] == checkout
    assert kwargs["close_fds"] is True
    if os.name == "nt":
        assert kwargs["creationflags"] == refresh._detached_creationflags()
        assert kwargs["creationflags"] != 0
    else:
        assert kwargs["start_new_session"] is True


def test_schedule_self_refresh_spawns_isolated_detached_worker(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, _ = _seed_tool_install(tmp_path, windows_layout=True)
    home = tmp_path / "codex-home"
    captured: dict[str, object] = {}

    def fake_popen(command: list[str], **kwargs: object) -> SimpleNamespace:
        captured["command"] = command
        captured["kwargs"] = kwargs
        return SimpleNamespace(pid=42424)

    monkeypatch.setattr(refresh.subprocess, "Popen", fake_popen)

    scheduled = refresh.schedule_self_refresh(
        checkout,
        locations,
        host="codex",
        home=home,
        parent_pid=12345,
    )

    assert scheduled.worker_pid == 42424
    command = captured["command"]
    assert isinstance(command, list)
    assert command[1:4] == [
        "-I",
        str(checkout / "src" / "agent_workflows" / "refresh.py"),
        "--worker",
    ]
    assert command[4:6] == ["--wait-pid", "12345"]
    kwargs = captured["kwargs"]
    assert isinstance(kwargs, dict)
    _assert_detached_popen_kwargs(kwargs, checkout)


def test_cli_refresh_hands_off_to_post_exit_worker_on_self_refresh(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, _ = _seed_tool_install(tmp_path, windows_layout=True)
    home = tmp_path / "codex-home"
    monkeypatch.setenv("CODEX_HOME", str(home))
    log_path = tmp_path / "refresh.log"
    scheduled_calls: list[tuple[Path, refresh.ToolLocations, str, Path]] = []

    def fake_schedule(
        source: Path,
        resolved: refresh.ToolLocations,
        *,
        host: str,
        home: Path,
    ) -> refresh.ScheduledRefresh:
        scheduled_calls.append((source, resolved, host, home))
        return refresh.ScheduledRefresh(
            source=source,
            host=host,
            home=home,
            log_path=log_path,
            worker_pid=9876,
        )

    def fail_sync_install(_source: Path) -> Path:
        raise AssertionError("synchronous _refresh_editable_cli must not run during self-refresh")

    monkeypatch.setattr(agents_cli, "_try_resolve_tool_locations", lambda _source: locations)
    monkeypatch.setattr(agents_cli, "is_self_refresh", lambda _locations: True)
    monkeypatch.setattr(agents_cli, "schedule_self_refresh", fake_schedule)
    monkeypatch.setattr(agents_cli, "_refresh_editable_cli", fail_sync_install)

    dry_run = runner.invoke(create_app(), ["refresh", "--source", str(checkout), "--dry-run"])
    assert dry_run.exit_code == 0
    assert "post-exit detached worker handoff" in dry_run.output
    assert scheduled_calls == []

    result = runner.invoke(create_app(), ["refresh", "--source", str(checkout)])
    assert result.exit_code == 0
    assert scheduled_calls == [(checkout, locations, "codex", home)]
    assert "scheduled post-exit refresh (worker PID 9876)" in result.output
    assert f"Status log: {log_path}" in result.output


def test_execute_worker_waits_for_real_parent_exit_and_refreshes(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    is_windows = os.name == "nt"
    locations, _ = _seed_tool_install(tmp_path, windows_layout=is_windows)
    shim_name = "agents.exe" if is_windows else "agents"
    home = tmp_path / "codex-home"
    log_path = tmp_path / "worker-ok.log"
    events: list[str] = []

    sleeper = subprocess.Popen(
        [sys.executable, "-c", "import time; time.sleep(0.15)"],
        shell=False,
    )
    # Reap the short-lived child on exit so POSIX os.kill(pid, 0) does not see a zombie.
    reaper = threading.Thread(target=sleeper.wait, daemon=True)
    reaper.start()
    try:

        def fake_run(
            arguments: list[str],
            **_kwargs: object,
        ) -> subprocess.CompletedProcess[str]:
            assert sleeper.poll() is not None, "worker started uv before parent exited"
            if arguments[0] == "uv":
                events.append("uv-install")
                shim = locations.bin_dir / shim_name
                shim.write_text("agents-v2", encoding="utf-8")
                shim.chmod(0o755)
                return subprocess.CompletedProcess(arguments, 0, "", "")
            events.append("install-skills")
            return subprocess.CompletedProcess(arguments, 0, f"Codex home: {home}\n", "")

        monkeypatch.setattr(refresh.subprocess, "run", fake_run)

        exit_code = refresh.execute_worker(
            wait_pid=sleeper.pid,
            source=checkout,
            locations=locations,
            host="codex",
            home=home,
            log_path=log_path,
        )
    finally:
        reaper.join(timeout=5)

    assert exit_code == 0
    assert events == ["uv-install", "install-skills"]
    log_text = log_path.read_text(encoding="utf-8")
    assert "Status: OK" in log_text
    assert f"Codex home: {home}" in log_text


def test_execute_worker_aborts_before_uv_when_executable_lock_persists(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, seeded_files = _seed_tool_install(tmp_path, windows_layout=True)
    home = tmp_path / "codex-home"
    log_path = tmp_path / "worker-locked.log"

    monkeypatch.setattr(refresh, "wait_for_process_exit", lambda _pid: True)
    monkeypatch.setattr(refresh, "wait_for_locks_released", lambda _locations: False)
    monkeypatch.setattr(
        refresh.subprocess,
        "run",
        lambda *_a, **_kw: (_ for _ in ()).throw(AssertionError("uv must not run while locked")),
    )

    exit_code = refresh.execute_worker(
        wait_pid=999999,
        source=checkout,
        locations=locations,
        host="codex",
        home=home,
        log_path=log_path,
    )

    assert exit_code == 1
    assert "Status: FAILED" in log_path.read_text(encoding="utf-8")
    for path, content in seeded_files.items():
        assert path.read_text(encoding="utf-8") == content


def test_execute_worker_logs_failure_and_preserves_previous_install(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    checkout = _create_checkout(tmp_path)
    locations, seeded_files = _seed_tool_install(tmp_path, windows_layout=True)
    home = tmp_path / "codex-home"
    log_path = tmp_path / "worker-fail.log"

    def fail_uv(arguments: list[str], **_kwargs: object) -> subprocess.CompletedProcess[str]:
        shutil.rmtree(locations.env_dir / "Lib")
        return subprocess.CompletedProcess(arguments, 1, "", "simulated network error\n")

    monkeypatch.setattr(refresh, "wait_for_process_exit", lambda _pid: True)
    monkeypatch.setattr(refresh, "wait_for_locks_released", lambda _locations: True)
    monkeypatch.setattr(refresh.subprocess, "run", fail_uv)

    exit_code = refresh.execute_worker(
        wait_pid=999999,
        source=checkout,
        locations=locations,
        host="codex",
        home=home,
        log_path=log_path,
    )

    assert exit_code == 1
    log_text = log_path.read_text(encoding="utf-8")
    assert "Status: FAILED" in log_text
    assert "Previous working installation was restored." in log_text
    for path, content in seeded_files.items():
        assert path.read_text(encoding="utf-8") == content


def test_worker_script_runs_standalone_under_isolated_python() -> None:
    script = Path(refresh.__file__).resolve()
    completed = subprocess.run(
        [sys.executable, "-I", str(script), "--help"],
        shell=False,
        check=False,
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0
    assert "--wait-pid" in completed.stdout
    assert "--worker" in completed.stdout
