"""Deterministic resource budgets, worktree hygiene, and gate-digest reuse."""

from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .library import LibraryError

DEFAULT_MIN_FREE_GB = 50.0
DEFAULT_MAX_PRODUCT_GB = 25.0
DEFAULT_MAX_WORKTREES = 2
MAX_TMP_ENTRIES_ADVISORY = 50
_MAX_SCAN_FILES = 100_000


@dataclass(frozen=True, slots=True)
class ResourceCheck:
    """One read-only resource or workspace hygiene observation."""

    name: str
    ok: bool
    detail: str
    advisory: bool = False


@dataclass(frozen=True, slots=True)
class WorktreeSummary:
    """Summary of Git worktrees discovered for a repository."""

    active: int
    prunable: int
    temp_paths: tuple[str, ...]


def disk_free_gb(target: Path) -> float:
    """Return available disk space in gibibytes on the target path's volume."""
    resolved = target.expanduser().resolve()
    probe = resolved if resolved.exists() else resolved.parent
    usage = shutil.disk_usage(probe)
    return usage.free / (1024**3)


def _is_temp_worktree(path_text: str) -> bool:
    normalized = path_text.replace("\\", "/").casefold()
    temp_roots = {
        Path(tempfile.gettempdir()).as_posix().casefold().rstrip("/"),
        "/tmp",
        "/private/tmp",
    }
    if any(normalized == root or normalized.startswith(f"{root}/") for root in temp_roots if root):
        return True
    return "/appdata/local/temp/" in normalized


def _parse_worktree_porcelain(stdout: str) -> WorktreeSummary:
    active = 0
    prunable = 0
    temp_paths: list[str] = []
    current_path: str | None = None
    current_prunable = False
    for raw_line in (*stdout.splitlines(), ""):
        line = raw_line.strip()
        if not line:
            if current_path is not None:
                prunable += int(current_prunable)
                active += int(not current_prunable)
                if _is_temp_worktree(current_path):
                    temp_paths.append(current_path)
            current_path, current_prunable = None, False
        elif line.startswith("worktree "):
            current_path = line.removeprefix("worktree ").strip()
        elif line.startswith("prunable"):
            current_prunable = True
    return WorktreeSummary(active=active, prunable=prunable, temp_paths=tuple(temp_paths))


def inspect_worktrees(target: Path) -> WorktreeSummary | None:
    """Inspect Git worktrees read-only; return None when not in a Git work tree."""
    if shutil.which("git") is None:
        return None
    try:
        completed = subprocess.run(
            ["git", "worktree", "list", "--porcelain"],
            cwd=target,
            shell=False,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if completed.returncode != 0:
        return None
    return _parse_worktree_porcelain(completed.stdout)


def _directory_bytes_bounded(root: Path, max_files: int = _MAX_SCAN_FILES) -> tuple[int, bool]:
    """Sum file bytes under root with a file cap so pathological temp trees cannot hang."""
    total = 0
    seen = 0
    stack = [root]
    while stack:
        current = stack.pop()
        try:
            with os.scandir(current) as entries:
                for entry in entries:
                    if entry.is_symlink():
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(Path(entry.path))
                    elif entry.is_file(follow_symlinks=False):
                        seen += 1
                        try:
                            total += entry.stat(follow_symlinks=False).st_size
                        except OSError:
                            pass
                        if seen >= max_files:
                            return total, True
        except OSError:
            continue
    return total, False


def measure_build_footprint(target: Path) -> tuple[float, bool, int]:
    """Return (gigabytes, truncated, tmp_entry_count) for local build/temp folders."""
    resolved = target.expanduser().resolve()
    total_bytes = 0
    truncated = False
    for name in ("target", ".cargo-home", ".tmp"):
        candidate = resolved / name
        if candidate.is_dir() and not candidate.is_symlink():
            size, hit_cap = _directory_bytes_bounded(candidate)
            total_bytes += size
            truncated = truncated or hit_cap
    tmp_dir = resolved / ".tmp"
    tmp_entries = 0
    if tmp_dir.is_dir() and not tmp_dir.is_symlink():
        try:
            with os.scandir(tmp_dir) as entries:
                tmp_entries = sum(1 for _ in entries)
        except OSError:
            tmp_entries = 0
    return total_bytes / (1024**3), truncated, tmp_entries


def _worktree_check(resolved: Path, max_worktrees: int) -> ResourceCheck | None:
    worktrees = inspect_worktrees(resolved)
    if worktrees is None:
        return None
    wt_ok = (
        worktrees.active <= max_worktrees and worktrees.prunable == 0 and not worktrees.temp_paths
    )
    detail = (
        f"{worktrees.active} active (max {max_worktrees}), "
        f"{worktrees.prunable} prunable, {len(worktrees.temp_paths)} in system temp"
    )
    return ResourceCheck(name="Git worktrees", ok=wt_ok, detail=detail)


def _rust_cache_check(resolved: Path) -> ResourceCheck | None:
    if not (resolved / "Cargo.toml").is_file():
        return None
    shared_target = bool(os.environ.get("CARGO_TARGET_DIR"))
    wrapper = os.environ.get("RUSTC_WRAPPER", "")
    debug_info = os.environ.get("CARGO_PROFILE_DEV_DEBUG", "")
    return ResourceCheck(
        name="Rust cache configuration",
        ok=shared_target or bool(wrapper),
        detail=(
            f"CARGO_TARGET_DIR={'set' if shared_target else 'unset'}, "
            f"RUSTC_WRAPPER={wrapper or 'unset'}, "
            f"CARGO_PROFILE_DEV_DEBUG={debug_info or 'default'}"
        ),
        advisory=True,
    )


def check_resources(
    target: Path,
    *,
    min_free_gb: float = DEFAULT_MIN_FREE_GB,
    max_product_gb: float = DEFAULT_MAX_PRODUCT_GB,
    max_worktrees: int = DEFAULT_MAX_WORKTREES,
) -> tuple[ResourceCheck, ...]:
    """Evaluate deterministic disk, worktree, and cache budgets without mutating files."""
    resolved = target.expanduser().resolve()
    if not resolved.is_dir():
        raise LibraryError(f"target project is not a directory: {target}")

    free_gb = disk_free_gb(resolved)
    checks: list[ResourceCheck] = [
        ResourceCheck(
            name="Disk free space",
            ok=free_gb >= min_free_gb,
            detail=f"{free_gb:.1f} GB free (minimum {min_free_gb:.1f} GB)",
        )
    ]
    if (wt_check := _worktree_check(resolved, max_worktrees)) is not None:
        checks.append(wt_check)

    footprint_gb, truncated, tmp_entries = measure_build_footprint(resolved)
    suffix = "+ (scan cap reached)" if truncated else ""
    checks.append(
        ResourceCheck(
            name="Local build footprint",
            ok=footprint_gb <= max_product_gb and not truncated,
            detail=f"{footprint_gb:.2f} GB{suffix} (ceiling {max_product_gb:.1f} GB)",
        )
    )
    if tmp_entries > MAX_TMP_ENTRIES_ADVISORY:
        checks.append(
            ResourceCheck(
                name="Temp directory hygiene",
                ok=False,
                detail=f"{tmp_entries} entries in .tmp/ (threshold {MAX_TMP_ENTRIES_ADVISORY})",
                advisory=True,
            )
        )
    if (rust_check := _rust_cache_check(resolved)) is not None:
        checks.append(rust_check)
    return tuple(checks)


def resources_ok(checks: tuple[ResourceCheck, ...]) -> bool:
    """Return True when every non-advisory resource budget check passes."""
    return all(check.ok for check in checks if not check.advisory)


def recommended_env(
    language: str,
    *,
    shell: str = "posix",
    shared_root: Path | None = None,
) -> str:
    """Render deterministic environment variables for low-footprint local builds."""
    normalized_lang = language.casefold()
    normalized_shell = shell.casefold()
    if normalized_lang not in {"rust", "python"}:
        raise LibraryError(f"unsupported language for resource env: {language}; use rust or python")
    if normalized_shell not in {"posix", "powershell"}:
        raise LibraryError(f"unsupported shell: {shell}; use posix or powershell")

    root = (shared_root or (Path.home() / ".cache" / "172x")).expanduser()
    pairs: list[tuple[str, str]]
    if normalized_lang == "rust":
        pairs = [
            ("CARGO_TARGET_DIR", str(root / "cargo-target")),
            ("CARGO_PROFILE_DEV_DEBUG", "line-tables-only"),
            ("CARGO_INCREMENTAL", "0"),
        ]
        if shutil.which("sccache") is not None:
            pairs.append(("RUSTC_WRAPPER", "sccache"))
    else:
        pairs = [
            ("PYTHONDONTWRITEBYTECODE", "1"),
            ("UV_CACHE_DIR", str(root / "uv-cache")),
        ]

    if normalized_shell == "powershell":
        return "\n".join(f"$env:{key} = '{value}'" for key, value in pairs)
    return "\n".join(f'export {key}="{value}"' for key, value in pairs)


def _git_output(target: Path, args: tuple[str, ...]) -> str:
    if shutil.which("git") is None:
        raise LibraryError("gate-digest requires 'git' on PATH")
    completed = subprocess.run(
        ["git", *args],
        cwd=target,
        shell=False,
        check=False,
        capture_output=True,
        text=True,
        timeout=15,
    )
    if completed.returncode != 0:
        detail = completed.stderr.strip() or completed.stdout.strip() or "git command failed"
        raise LibraryError(f"git {' '.join(args)} failed: {detail}")
    return completed.stdout


def gate_digest(
    target: Path,
    gate_commands: tuple[tuple[str, ...], ...] = (),
) -> tuple[str, bool]:
    """Compute a deterministic (digest, is_clean) fingerprint for gate-result reuse."""
    resolved = target.expanduser().resolve()
    if not resolved.is_dir():
        raise LibraryError(f"target project is not a directory: {target}")
    head = _git_output(resolved, ("rev-parse", "HEAD")).strip()
    tree = _git_output(resolved, ("rev-parse", "HEAD^{tree}")).strip()
    status = _git_output(resolved, ("status", "--porcelain"))
    relevant_status = [
        line
        for line in status.splitlines()
        if not line[3:].startswith((".172x/active-workflow", ".172x/contexts.toml"))
    ]
    is_clean = not relevant_status
    hasher = hashlib.sha256()
    hasher.update(f"head={head}\ntree={tree}\nclean={is_clean}\n".encode())
    for command in gate_commands:
        hasher.update(f"cmd={' '.join(command)}\n".encode())
    if not is_clean:
        diff_text = _git_output(resolved, ("diff", "HEAD"))
        hasher.update(diff_text.encode("utf-8", errors="replace"))
        for line in sorted(relevant_status):
            hasher.update(f"status={line}\n".encode())
    prefix = "clean" if is_clean else "dirty"
    return f"{prefix}:{hasher.hexdigest()[:16]}", is_clean
