"""Compatibility imports for the original Codex integration API."""

from pathlib import Path

from .host_skills import (
    Action,
    active_workflow,
    default_host_home,
    install_plan,
    installed_capability_ids,
    integration_current,
    launch_host,
    managed_files,
    select_workflow,
    uninstall_plan,
    workflow_integration_current,
    workflow_skill_title,
)
from .host_skills import (
    install_host as install_codex,
)
from .host_skills import (
    uninstall_host as uninstall_codex,
)

__all__ = [
    "Action",
    "active_workflow",
    "default_codex_home",
    "install_codex",
    "install_plan",
    "installed_capability_ids",
    "integration_current",
    "launch_codex",
    "managed_files",
    "select_workflow",
    "uninstall_codex",
    "uninstall_plan",
    "workflow_integration_current",
    "workflow_skill_title",
]


def default_codex_home() -> Path:
    """Return the current user's native Codex home."""
    return default_host_home("codex")


def launch_codex(target: Path, workflow_id: str, codex_options: tuple[str, ...] = ()) -> None:
    """Preserve the original Codex options keyword for existing callers."""
    launch_host(target, workflow_id, codex_options, host="codex")
