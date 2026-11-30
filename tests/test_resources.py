"""Tests for deterministic resource budgets, worktree hygiene, and gate digests."""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest
from typer.testing import CliRunner

from agent_workflows import resources
from agent_workflows.agents_cli import create_app
from agent_workflows.library import LibraryError
from agent_workflows.resources import (
    WorktreeSummary,
    check_resources,
    gate_digest,
    inspect_worktrees,
    measure_build_footprint,
    recommended_env,
    resources_ok,
)

runner = CliRunner()


def test_check_resources_passes_within_budgets(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(resources, "disk_free_gb", lambda _p: 120.0)
    monkeypatch.setattr(
        resources,
        "inspect_worktrees",
        lambda _p: WorktreeSummary(active=1, prunable=0, temp_paths=()),
    )

    checks = check_resources(tmp_path)

    assert resources_ok(checks)
    assert any(check.name == "Disk free space" and check.ok for check in checks)
    assert any(check.name == "Git worktrees" and check.ok for check in checks)
    assert any(check.name == "Local build footprint" and check.ok for check in checks)


def test_check_resources_fails_on_low_disk_temp_worktrees_or_large_footprint(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(resources, "disk_free_gb", lambda _p: 12.0)
    monkeypatch.setattr(
        resources,
        "inspect_worktrees",
        lambda _p: WorktreeSummary(
            active=3,
            prunable=2,
            temp_paths=("C:/Users/example/AppData/Local/Temp/vector-run",),
        ),
    )
    monkeypatch.setattr(resources, "measure_build_footprint", lambda _p: (31.5, False, 75))

    checks = check_resources(tmp_path, min_free_gb=50.0, max_product_gb=25.0, max_worktrees=2)
    by_name = {check.name: check for check in checks}

    assert not resources_ok(checks)
    assert not by_name["Disk free space"].ok
    assert not by_name["Git worktrees"].ok
    assert not by_name["Local build footprint"].ok
    assert by_name["Temp directory hygiene"].advisory
    assert not by_name["Temp directory hygiene"].ok


def test_inspect_worktrees_parses_porcelain_output(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    porcelain = (
        "worktree C:/dev/repo\nHEAD abc\nbranch refs/heads/main\n\n"
        "worktree C:/Users/dev/AppData/Local/Temp/feature-1\n"
        "HEAD def\nbranch refs/heads/feat/one\nprunable gitdir file points to non-existent\n\n"
    )
    monkeypatch.setattr(resources.shutil, "which", lambda _name: "/usr/bin/git")
    monkeypatch.setattr(
        resources.subprocess,
        "run",
        lambda *_a, **_kw: subprocess.CompletedProcess([], 0, porcelain, ""),
    )

    summary = inspect_worktrees(tmp_path)

    assert summary == WorktreeSummary(
        active=1,
        prunable=1,
        temp_paths=("C:/Users/dev/AppData/Local/Temp/feature-1",),
    )


def test_measure_build_footprint_counts_local_target_and_tmp(tmp_path: Path) -> None:
    (tmp_path / "target").mkdir()
    (tmp_path / "target" / "artifact.bin").write_bytes(b"x" * 2048)
    (tmp_path / ".tmp").mkdir()
    (tmp_path / ".tmp" / "case-1").mkdir()
    (tmp_path / ".tmp" / "case-2").mkdir()

    gb, truncated, tmp_entries = measure_build_footprint(tmp_path)

    assert gb > 0
    assert not truncated
    assert tmp_entries == 2


def test_recommended_env_supports_rust_python_posix_and_powershell(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(
        resources.shutil, "which", lambda name: "/bin/sccache" if name == "sccache" else None
    )

    rust_ps = recommended_env("rust", shell="powershell", shared_root=tmp_path)
    rust_sh = recommended_env("rust", shell="posix", shared_root=tmp_path)
    py_sh = recommended_env("python", shell="posix", shared_root=tmp_path)

    assert "$env:CARGO_TARGET_DIR" in rust_ps
    assert "$env:CARGO_PROFILE_DEV_DEBUG = 'line-tables-only'" in rust_ps
    assert "$env:RUSTC_WRAPPER = 'sccache'" in rust_ps
    assert 'export CARGO_INCREMENTAL="0"' in rust_sh
    assert 'export PYTHONDONTWRITEBYTECODE="1"' in py_sh

    with pytest.raises(LibraryError, match="unsupported language"):
        recommended_env("ruby")
    with pytest.raises(LibraryError, match="unsupported shell"):
        recommended_env("rust", shell="fish")


def test_gate_digest_distinguishes_clean_dirty_and_changed_trees(tmp_path: Path) -> None:
    def run_git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    run_git("init")
    run_git("config", "user.email", "test@example.com")
    run_git("config", "user.name", "Test")
    tracked = tmp_path / "app.py"
    tracked.write_text("x = 1\n", encoding="utf-8")
    run_git("add", "app.py")
    run_git("commit", "-m", "init")

    d1, clean1 = gate_digest(tmp_path, (("pytest",),))
    d2, clean2 = gate_digest(tmp_path, (("pytest",),))
    assert clean1 and clean2
    assert d1 == d2
    assert d1.startswith("clean:")

    tracked.write_text("x = 2\n", encoding="utf-8")
    d3, clean3 = gate_digest(tmp_path, (("pytest",),))
    assert not clean3
    assert d3.startswith("dirty:")
    assert d3 != d1


def test_cli_resources_subcommands(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    monkeypatch.setattr(resources, "disk_free_gb", lambda _p: 100.0)
    monkeypatch.setattr(resources, "inspect_worktrees", lambda _p: None)

    check_res = runner.invoke(create_app(), ["resources", "check", "--target", str(tmp_path)])
    env_res = runner.invoke(
        create_app(),
        [
            "resources",
            "env",
            "--language",
            "rust",
            "--shell",
            "powershell",
            "--shared-root",
            str(tmp_path),
        ],
    )

    assert check_res.exit_code == 0, check_res.output
    assert "Disk free space: OK" in check_res.output
    assert env_res.exit_code == 0, env_res.output
    assert "$env:CARGO_PROFILE_DEV_DEBUG = 'line-tables-only'" in env_res.output
