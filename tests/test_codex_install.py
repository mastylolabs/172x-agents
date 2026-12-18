import re
from collections.abc import Callable
from pathlib import Path

import pytest

from agent_workflows.codex import (
    active_workflow,
    install_codex,
    installed_capability_ids,
    integration_current,
    managed_files,
    select_workflow,
    uninstall_codex,
)
from agent_workflows.library import LibraryError

SUPPORT_PATH = re.compile(
    r"(?<![a-z0-9_./-])"
    r"((?:references|assets)/(?:[a-z0-9][a-z0-9.-]*/)*"
    r"[a-z0-9][a-z0-9.-]*\.(?:md|mmd|toml|yaml))"
)


def test_global_install_is_idempotent_and_leaves_project_files_alone(tmp_path: Path) -> None:
    home = tmp_path / "codex-home"
    unrelated = home / "config.toml"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("model = 'example'\n", encoding="utf-8")

    first = install_codex(home)
    second = install_codex(home)

    assert all(action == "CREATE" for action, _, _ in first)
    assert all(action == "UNCHANGED" for action, _, _ in second)
    assert unrelated.read_text(encoding="utf-8") == "model = 'example'\n"
    assert integration_current(home)
    assert len(installed_capability_ids(home)) == 14
    assert all((home / relative).is_file() for relative in managed_files())
    assert (home / "skills/172x-system-architect/SKILL.md").is_file()
    assert "../172x-agents/references/agents/platform/system-architect.md" in (
        home / "skills/172x-system-architect/SKILL.md"
    ).read_text(encoding="utf-8")
    for workflow_id in ("fast", "dev", "dev-loop", "product"):
        assert (home / f"skills/172x-agents/references/workflows/{workflow_id}.md").is_file()
    _assert_support_paths_are_closed(managed_files())


def test_focused_global_install_is_exact_idempotent_and_path_closed(tmp_path: Path) -> None:
    home = tmp_path / "codex-home"
    unrelated = home / "skills/unrelated/SKILL.md"
    unrelated.parent.mkdir(parents=True)
    unrelated.write_text("keep\n", encoding="utf-8")

    expected = managed_files(only=("codebase-auditor",))
    first = install_codex(home, only=("codebase-auditor",))
    second = install_codex(home, only=("codebase-auditor",))

    installed = {
        path.relative_to(home) for path in home.rglob("*") if path.is_file() and path != unrelated
    }
    assert installed == set(expected)
    assert installed_capability_ids(home) == ("codebase-auditor",)
    assert all(action == "CREATE" for action, _, _ in first)
    assert all(action == "UNCHANGED" for action, _, _ in second)
    assert unrelated.read_text(encoding="utf-8") == "keep\n"
    _assert_support_paths_are_closed(expected)


def test_focused_workflow_install_includes_declared_specialists_only(tmp_path: Path) -> None:
    home = tmp_path / "codex-home"
    expected = managed_files(only=("dev-loop",))

    install_codex(home, only=("dev-loop",))

    for agent_id in ("brief-planner", "engineer", "verifier"):
        assert (home / "skills" / f"172x-{agent_id}/SKILL.md").is_file()
    assert (home / "skills/172x-dev-loop/SKILL.md").is_file()
    assert not (home / "skills/172x-product").exists()
    assert not (home / "skills/172x-security-specialist").exists()
    assert _installed_known_files(home) == set(expected)
    _assert_support_paths_are_closed(expected)


def test_legacy_v1_skills_conflict_until_force_cleans_them(tmp_path: Path) -> None:
    home = tmp_path / "codex-home"
    legacy = home / "skills/172x-operational-readiness-reviewer/SKILL.md"
    legacy.parent.mkdir(parents=True)
    legacy.write_text("old v1 skill\n", encoding="utf-8")

    with pytest.raises(LibraryError, match="conflicts"):
        install_codex(home)

    install_codex(home, force=True)
    assert not legacy.exists()


def test_global_install_refuses_managed_path_symlinks(
    tmp_path: Path, directory_symlink: Callable[[Path, Path], None]
) -> None:
    home = tmp_path / "codex-home"
    outside = tmp_path / "outside"
    home.mkdir()
    outside.mkdir()
    directory_symlink(home / "skills", outside)

    with pytest.raises(LibraryError, match="conflicts"):
        install_codex(home)

    assert list(outside.iterdir()) == []


def test_global_uninstall_can_target_one_capability_and_refuses_modified_skill(
    tmp_path: Path,
) -> None:
    home = tmp_path / "codex-home"
    install_codex(home)

    uninstall_codex(home, only=("system-architect",))
    assert not (home / "skills/172x-system-architect").exists()
    assert (home / "skills/172x-agents/SKILL.md").is_file()

    modified = home / "skills/172x-engineer/SKILL.md"
    modified.write_text("modified\n", encoding="utf-8")
    with pytest.raises(LibraryError, match="uninstall has conflicts"):
        uninstall_codex(home, only=("engineer",))

    uninstall_codex(home, only=("engineer",), force=True)
    assert not modified.exists()


def test_workflow_selection_uses_global_install_and_local_exclude(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    home = tmp_path / "codex-home"
    project = tmp_path / "project"
    project.mkdir()
    (project / ".git").mkdir()
    monkeypatch.setenv("CODEX_HOME", str(home))
    install_codex(home)
    monkeypatch.setattr("agent_workflows.profiles.shutil.which", lambda _v: "/usr/bin/git")
    monkeypatch.setattr(
        "agent_workflows.profiles.subprocess.run",
        lambda *_a, **_kw: type("Result", (), {"returncode": 0, "stdout": ".git/info/exclude\n"})(),
    )

    path = select_workflow(project, "dev")

    assert path.read_text(encoding="utf-8") == "dev\n"
    assert active_workflow(project) == "dev"
    assert (project / ".git/info/exclude").read_text(encoding="utf-8") == ".172x/\n"


def _assert_support_paths_are_closed(files: dict[Path, bytes]) -> None:
    support_root = Path("skills/172x-agents")
    for relative, contents in files.items():
        if relative.suffix not in {".md", ".mmd", ".toml", ".yaml"}:
            continue
        for support_path in SUPPORT_PATH.findall(contents.decode("utf-8")):
            assert support_root / support_path in files, (relative, support_path)


def _installed_known_files(home: Path) -> set[Path]:
    return {relative for relative in managed_files() if (home / relative).is_file()}
