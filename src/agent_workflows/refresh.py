"""Safe cross-platform CLI self-refresh with backup/rollback and post-exit handoff."""

from __future__ import annotations

import argparse
import contextlib
import ctypes
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import time
import tomllib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

TOOL_PACKAGE_NAME = "172x-agents"
_SHIM_NAMES = ("agents", "agents.exe", "172x-agents", "172x-agents.exe")
_WINDOWS_ENV_EXECUTABLES = ("python.exe", "pythonw.exe", "agents.exe", "172x-agents.exe")
_HOST_ENV_VARS = {
    "codex": "CODEX_HOME",
    "antigravity": "ANTIGRAVITY_HOME",
    "claude": "CLAUDE_CONFIG_DIR",
    "gemini": "GEMINI_CLI_HOME",
    "cursor": "CURSOR_CONFIG_DIR",
}


class RefreshError(ValueError):
    """Raised when a safe CLI refresh cannot proceed or fails."""


@dataclass(frozen=True, slots=True)
class ToolLocations:
    """Resolved uv tool environment directory and executable bin directory."""

    uv: str
    tool_dir: Path
    bin_dir: Path

    @property
    def env_dir(self) -> Path:
        return self.tool_dir / TOOL_PACKAGE_NAME


@dataclass(frozen=True, slots=True)
class ScheduledRefresh:
    """Metadata returned when self-refresh hands off to an external post-exit worker."""

    source: Path
    host: str
    home: Path
    log_path: Path
    worker_pid: int


def find_refresh_source(start: Path) -> Path:
    """Find the nearest 172X Agents checkout containing canonical project metadata."""
    candidate = start.expanduser().resolve()
    if candidate.is_file():
        candidate = candidate.parent
    for directory in (candidate, *candidate.parents):
        metadata_path = directory / "pyproject.toml"
        if not metadata_path.is_file():
            continue
        try:
            metadata = tomllib.loads(metadata_path.read_text(encoding="utf-8"))
        except (OSError, tomllib.TOMLDecodeError) as error:
            raise RefreshError(f"invalid project metadata: {metadata_path}") from error
        project = metadata.get("project")
        if isinstance(project, dict) and project.get("name") == TOOL_PACKAGE_NAME:
            return directory
    raise RefreshError(
        "agents refresh must run inside a local 172x-agents checkout; "
        "use --source PATH to specify one"
    )


def _run_uv_query(uv: str, args: tuple[str, ...], cwd: Path) -> Path:
    completed = subprocess.run(
        [uv, *args],
        cwd=cwd,
        shell=False,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip() or "unknown uv error"
        raise RefreshError(f"could not locate uv directory ({' '.join(args)}): {detail}")
    raw = completed.stdout.strip()
    if not raw:
        raise RefreshError(f"uv returned an empty path for: {' '.join(args)}")
    resolved = Path(raw).expanduser()
    return resolved if resolved.is_absolute() else (cwd / resolved)


def resolve_tool_locations(source: Path, *, uv_executable: str | None = None) -> ToolLocations:
    """Query uv for its tool root and bin directory without mutating anything."""
    uv = uv_executable or shutil.which("uv")
    if uv is None:
        raise RefreshError("agents refresh requires 'uv' on PATH")
    tool_dir = _run_uv_query(uv, ("tool", "dir"), source)
    bin_dir = _run_uv_query(uv, ("tool", "dir", "--bin"), source)
    return ToolLocations(uv=uv, tool_dir=tool_dir, bin_dir=bin_dir)


def _normalize_path(path: Path, *, resolve_symlinks: bool) -> Path:
    expanded = path.expanduser()
    normalized = expanded.resolve() if resolve_symlinks else Path(os.path.abspath(expanded))
    return Path(os.path.normcase(str(normalized))) if os.name == "nt" else normalized


def _is_within(path: Path, parent: Path) -> bool:
    for resolve_symlinks in (False, True):
        try:
            _normalize_path(path, resolve_symlinks=resolve_symlinks).relative_to(
                _normalize_path(parent, resolve_symlinks=resolve_symlinks)
            )
            return True
        except (OSError, ValueError):
            continue
    return False


def _argv0_matches_tool(raw_argv0: str, locations: ToolLocations) -> bool:
    if not raw_argv0:
        return False
    argv_path = Path(raw_argv0).expanduser()
    if not argv_path.is_absolute():
        located = shutil.which(raw_argv0)
        if located is None:
            return False
        argv_path = Path(located)
    if _is_within(argv_path, locations.env_dir):
        return True
    for resolve_symlinks in (False, True):
        normalized_argv = _normalize_path(argv_path, resolve_symlinks=resolve_symlinks)
        for name in _SHIM_NAMES:
            candidate = _normalize_path(locations.bin_dir / name, resolve_symlinks=resolve_symlinks)
            if normalized_argv == candidate:
                return True
    return False


def is_self_refresh(
    locations: ToolLocations,
    *,
    current_prefix: Path | None = None,
    current_executable: Path | None = None,
    current_argv0: str | None = None,
) -> bool:
    """Return True when the active Python process executes from the target uv tool environment."""
    prefix = current_prefix or Path(sys.prefix)
    executable = current_executable or Path(sys.executable)
    if _is_within(prefix, locations.env_dir) or _is_within(executable, locations.env_dir):
        return True
    raw_argv0 = sys.argv[0] if current_argv0 is None and sys.argv else (current_argv0 or "")
    return _argv0_matches_tool(raw_argv0, locations)


def resolve_installed_executable(bin_dir: Path, *, is_windows: bool | None = None) -> Path:
    """Return the installed agents executable, handling Windows `.exe` shims cleanly."""
    windows = (os.name == "nt") if is_windows is None else is_windows
    candidates = ("agents.exe", "agents") if windows else ("agents", "agents.exe")
    for name in candidates:
        candidate = bin_dir / name
        if candidate.is_file() and (windows or os.access(candidate, os.X_OK)):
            return candidate
    expected = bin_dir / ("agents.exe" if windows else "agents")
    raise RefreshError(f"refreshed agents executable is unavailable: {expected}")


def _base_python_candidates(names: tuple[str, ...]) -> list[Path]:
    base_prefix = Path(sys.base_prefix).expanduser()
    directories = (base_prefix, base_prefix / "bin", base_prefix / "Scripts")
    return [directory / name for directory in directories for name in names]


def _path_python_candidates(names: tuple[str, ...]) -> list[Path]:
    found: list[Path] = []
    for name in names:
        located = shutil.which(name)
        if located is not None:
            found.append(Path(located))
    return found


def find_external_python(locations: ToolLocations) -> Path:
    """Locate a Python interpreter outside the target uv tool venv for safe handoff."""
    names = ("python.exe", "python") if os.name == "nt" else ("python3", "python")
    candidates = [*_base_python_candidates(names), *_path_python_candidates(names)]
    for candidate in candidates:
        if candidate.is_file() and not _is_within(candidate, locations.env_dir):
            return candidate.resolve()
    raise RefreshError(
        "could not locate an external Python interpreter outside the active uv tool environment"
    )


def _handle_readonly_remove(
    func: Callable[[str], object],
    path: str,
    _exc: BaseException,
) -> None:
    os.chmod(path, stat.S_IWRITE)
    func(path)


def _remove_tree_with_retry(path: Path, *, attempts: int = 8, delay_s: float = 0.15) -> None:
    if not path.exists() and not path.is_symlink():
        return
    if path.is_symlink() or path.is_file():
        path.unlink()
        return
    last_error: OSError | None = None
    for attempt in range(attempts):
        try:
            shutil.rmtree(path, onexc=_handle_readonly_remove)
            return
        except OSError as error:
            last_error = error
            if attempt + 1 < attempts:
                time.sleep(delay_s)
    if last_error is not None:
        raise last_error


def _snapshot_shims(bin_dir: Path, backup_dir: Path) -> bool:
    file_shims: list[Path] = []
    symlink_targets: dict[str, str] = {}
    for name in _SHIM_NAMES:
        shim = bin_dir / name
        if shim.is_symlink():
            symlink_targets[name] = os.readlink(shim)
        elif shim.is_file():
            file_shims.append(shim)
    if not file_shims and not symlink_targets:
        return False
    if file_shims:
        shim_backup = backup_dir / "bin"
        shim_backup.mkdir(parents=True, exist_ok=True)
        for shim in file_shims:
            shutil.copy2(shim, shim_backup / shim.name)
    if symlink_targets:
        (backup_dir / "bin-links.json").write_text(
            json.dumps(symlink_targets, sort_keys=True),
            encoding="utf-8",
        )
    return True


def backup_tool_installation(locations: ToolLocations) -> Path | None:
    """Snapshot the existing tool venv and bin shims to a sibling backup directory."""
    has_env = locations.env_dir.is_dir() and not locations.env_dir.is_symlink()
    has_shims = any(os.path.lexists(locations.bin_dir / name) for name in _SHIM_NAMES)
    if not has_env and not has_shims:
        return None
    locations.tool_dir.mkdir(parents=True, exist_ok=True)
    backup_dir = locations.tool_dir / f".{TOOL_PACKAGE_NAME}-backup-{os.getpid()}-{time.time_ns()}"
    backup_dir.mkdir(parents=True, exist_ok=False)
    try:
        if has_env:
            shutil.copytree(
                locations.env_dir,
                backup_dir / "env",
                symlinks=(os.name != "nt"),
            )
        _snapshot_shims(locations.bin_dir, backup_dir)
    except OSError as error:
        shutil.rmtree(backup_dir, ignore_errors=True)
        raise RefreshError(f"could not back up existing CLI installation: {error}") from error
    return backup_dir


def _restore_shims(backup_dir: Path, bin_dir: Path) -> bool:
    restored = False
    backup_bin = backup_dir / "bin"
    if backup_bin.is_dir():
        bin_dir.mkdir(parents=True, exist_ok=True)
        for saved in backup_bin.iterdir():
            if not saved.is_file():
                continue
            target = bin_dir / saved.name
            if target.is_symlink():
                target.unlink()
            shutil.copy2(saved, target)
            restored = True
    links_file = backup_dir / "bin-links.json"
    if links_file.is_file():
        bin_dir.mkdir(parents=True, exist_ok=True)
        links = json.loads(links_file.read_text(encoding="utf-8"))
        for name, link_target in links.items():
            destination = bin_dir / name
            if os.path.lexists(destination):
                destination.unlink()
            os.symlink(link_target, destination)
            restored = True
    return restored


def restore_tool_installation(backup_dir: Path | None, locations: ToolLocations) -> bool:
    """Restore a previously backed-up tool venv and bin shims after a failed refresh."""
    if backup_dir is None or not backup_dir.is_dir():
        return False
    restored = False
    backup_env = backup_dir / "env"
    if backup_env.is_dir():
        _remove_tree_with_retry(locations.env_dir)
        locations.env_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(backup_env), str(locations.env_dir))
        restored = True
    if _restore_shims(backup_dir, locations.bin_dir):
        restored = True
    shutil.rmtree(backup_dir, ignore_errors=True)
    return restored


def _format_recovery_message(
    error: Exception,
    backup_dir: Path | None,
    locations: ToolLocations,
) -> str:
    if backup_dir is None:
        return str(error)
    try:
        recovered = restore_tool_installation(backup_dir, locations)
    except OSError as restore_exc:
        return f"{error}. Previous installation could not be restored ({restore_exc})."
    if recovered:
        return f"{error}. Previous working installation was restored."
    return f"{error}. Previous installation could not be restored."


def install_editable_with_recovery(source: Path, locations: ToolLocations) -> Path:
    """Install editable CLI via uv, automatically restoring the previous install on failure."""
    backup_dir = backup_tool_installation(locations)
    try:
        completed = subprocess.run(
            [locations.uv, "tool", "install", "--editable", str(source), "--force"],
            cwd=source,
            shell=False,
            check=False,
            capture_output=True,
            text=True,
        )
        if completed.returncode != 0:
            detail = completed.stderr.strip() or completed.stdout.strip() or "unknown uv error"
            raise RefreshError(f"editable CLI refresh failed: {detail}")
        executable = resolve_installed_executable(locations.bin_dir)
    except (RefreshError, OSError) as error:
        message = _format_recovery_message(error, backup_dir, locations)
        raise RefreshError(message) from error
    if backup_dir is not None:
        shutil.rmtree(backup_dir, ignore_errors=True)
    return executable


def run_host_skill_install(executable: Path, source: Path, home: Path, host: str) -> str:
    """Invoke the freshly refreshed executable to update one host's global skills."""
    if host not in _HOST_ENV_VARS:
        raise RefreshError(f"unsupported host: {host}")
    environment = os.environ.copy()
    environment[_HOST_ENV_VARS[host]] = str(home.parent if host == "gemini" else home)
    completed = subprocess.run(
        [str(executable), "install", host, "--force"],
        cwd=source,
        env=environment,
        shell=False,
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip() or "unknown agents error"
        raise RefreshError(f"{host} skill refresh failed: {detail}")
    return completed.stdout.strip()


def wait_for_process_exit(pid: int, *, timeout_s: float = 15.0) -> bool:
    """Wait until the given process ID has exited so OS executable locks are released."""
    if pid <= 0 or pid == os.getpid():
        return True
    if os.name == "nt":
        return _wait_for_process_exit_windows(pid, timeout_s=timeout_s)
    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return True
        except PermissionError:
            time.sleep(0.05)
            continue
        time.sleep(0.05)
    return False


def _wait_for_process_exit_windows(pid: int, *, timeout_s: float) -> bool:
    windll = getattr(ctypes, "windll", None)
    if windll is None:
        return True
    synchronize = 0x00100000
    wait_object_0 = 0x00000000
    kernel32 = windll.kernel32
    handle = kernel32.OpenProcess(synchronize, False, int(pid))
    if not handle:
        return True
    try:
        result = kernel32.WaitForSingleObject(handle, int(timeout_s * 1000))
        return bool(result == wait_object_0)
    finally:
        kernel32.CloseHandle(handle)


def _is_file_writable(path: Path) -> bool:
    try:
        with path.open("r+b"):
            return True
    except OSError:
        return False


def _lock_probe_targets(locations: ToolLocations) -> list[Path]:
    candidates = [
        *(locations.bin_dir / name for name in _SHIM_NAMES),
        *(locations.env_dir / "Scripts" / name for name in _WINDOWS_ENV_EXECUTABLES),
    ]
    return [path for path in candidates if path.is_file() and not path.is_symlink()]


def _all_writable(targets: list[Path]) -> bool:
    return all(_is_file_writable(target) for target in targets)


def wait_for_locks_released(locations: ToolLocations, *, timeout_s: float = 5.0) -> bool:
    """Wait briefly on Windows for launcher shims and venv executables to release OS locks."""
    if os.name != "nt":
        return True
    targets = _lock_probe_targets(locations)
    deadline = time.monotonic() + timeout_s
    while targets and time.monotonic() < deadline:
        if _all_writable(targets):
            return True
        time.sleep(0.05)
    return _all_writable(targets)


def _worker_script_for_source(source: Path) -> tuple[Path, bool]:
    """Use the checkout's stdlib refresh.py directly when present; otherwise stage a temp copy."""
    checkout_script = source / "src" / "agent_workflows" / "refresh.py"
    if checkout_script.is_file():
        return checkout_script, False
    script_text = Path(__file__).read_text(encoding="utf-8")
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        prefix="172x-refresh-worker-",
        suffix=".py",
        delete=False,
    ) as handle:
        handle.write(script_text)
        return Path(handle.name), True


def _detached_creationflags() -> int:
    if os.name != "nt":
        return 0
    return int(
        getattr(subprocess, "DETACHED_PROCESS", 0)
        | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
        | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    )


def schedule_self_refresh(
    source: Path,
    locations: ToolLocations,
    *,
    host: str,
    home: Path,
    parent_pid: int | None = None,
) -> ScheduledRefresh:
    """Launch an external post-exit worker so the running CLI never replaces itself in place."""
    external_python = find_external_python(locations)
    worker_script, cleanup_script = _worker_script_for_source(source)
    log_dir = Path(tempfile.gettempdir()) / "172x-agents-refresh"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / f"refresh-{os.getpid()}-{time.time_ns()}.log"

    wait_pid = os.getpid() if parent_pid is None else parent_pid
    command = [
        str(external_python),
        "-I",
        str(worker_script),
        "--worker",
        "--wait-pid",
        str(wait_pid),
        "--source",
        str(source),
        "--uv",
        locations.uv,
        "--tool-dir",
        str(locations.tool_dir),
        "--bin-dir",
        str(locations.bin_dir),
        "--host",
        host,
        "--home",
        str(home),
        "--log",
        str(log_path),
    ]
    if cleanup_script:
        command.append("--cleanup-script")

    if os.name == "nt":
        process = subprocess.Popen(
            command,
            cwd=source,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            creationflags=_detached_creationflags(),
        )
    else:
        process = subprocess.Popen(
            command,
            cwd=source,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            close_fds=True,
            start_new_session=True,
        )
    return ScheduledRefresh(
        source=source,
        host=host,
        home=home,
        log_path=log_path,
        worker_pid=process.pid,
    )


def execute_worker(
    *,
    wait_pid: int,
    source: Path,
    locations: ToolLocations,
    host: str,
    home: Path,
    log_path: Path,
) -> int:
    """Run after the parent CLI exits: wait for lock release, backup, install, and refresh skills."""
    lines: list[str] = [f"Source: {source}", f"Host: {host}", f"Home: {home}"]
    exit_code = 0
    try:
        exited = wait_for_process_exit(wait_pid)
        if not exited:
            raise RefreshError(f"timed out waiting for parent process {wait_pid} to exit")
        if not wait_for_locks_released(locations):
            raise RefreshError(
                "active 172x-agents executable lock did not clear; "
                "close other 'agents' processes and retry"
            )
        executable = install_editable_with_recovery(source, locations)
        lines.append(f"Editable 'agents' CLI: refreshed ({executable})")
        skill_output = run_host_skill_install(executable, source, home, host)
        if skill_output:
            lines.append(skill_output)
        lines.append("Status: OK")
    except RefreshError as error:
        lines.append(f"Status: FAILED ({error})")
        exit_code = 1
    log_path.parent.mkdir(parents=True, exist_ok=True)
    log_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return exit_code


def _worker_main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="172X Agents detached self-refresh worker.")
    parser.add_argument("--worker", action="store_true", required=True)
    parser.add_argument("--wait-pid", type=int, required=True)
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--uv", required=True)
    parser.add_argument("--tool-dir", type=Path, required=True)
    parser.add_argument("--bin-dir", type=Path, required=True)
    parser.add_argument("--host", required=True)
    parser.add_argument("--home", type=Path, required=True)
    parser.add_argument("--log", type=Path, required=True)
    parser.add_argument("--cleanup-script", action="store_true")
    parsed = parser.parse_args(argv)
    try:
        locations = ToolLocations(uv=parsed.uv, tool_dir=parsed.tool_dir, bin_dir=parsed.bin_dir)
        return execute_worker(
            wait_pid=parsed.wait_pid,
            source=parsed.source,
            locations=locations,
            host=parsed.host,
            home=parsed.home,
            log_path=parsed.log,
        )
    finally:
        if parsed.cleanup_script:
            # Best-effort cleanup of staged temp worker script after execution.
            with contextlib.suppress(OSError):
                Path(__file__).unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(_worker_main())
