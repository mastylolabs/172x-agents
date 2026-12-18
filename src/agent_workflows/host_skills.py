"""Deterministic, portable native skill installation and launch for coding hosts."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from importlib import resources
from importlib.resources.abc import Traversable
from pathlib import Path
from typing import Literal

from .library import LibraryError, LibraryItem, find_item, load_library
from .profiles import SUPPORTED_HOSTS, ensure_activation_is_locally_ignored

Action = Literal["CREATE", "UNCHANGED", "CONFLICT", "REPLACE", "DELETE"]

_HOST_LABELS = {
    "codex": "Codex",
    "antigravity": "Antigravity",
    "claude": "Claude Code",
    "gemini": "Gemini CLI",
    "cursor": "Cursor",
}
_CLAUDE_MODELS = {"fast": "haiku", "standard": "sonnet", "deep": "opus"}

_LEGACY_SKILL_IDS = (
    "backend-architecture",
    "backend-engineer",
    "backend-implementation",
    "backend-review",
    "backend-reviewer",
    "brief",
    "brief-author",
    "coding",
    "design-architecture-review",
    "design-architecture-reviewer",
    "discovery",
    "discovery-specialist",
    "frontend-engineer",
    "frontend-implementation",
    "frontend-review",
    "frontend-reviewer",
    "idea-to-build",
    "idea-to-product",
    "market-research",
    "market-researcher",
    "operational-readiness-reviewer",
    "pr-review",
    "pr-reviewer",
    "principal-architect",
    "principal-codebase-reviewer",
    "principal-engineer",
    "principal-infrastructure-architect",
    "product-specification",
    "product-specification-specialist",
    "qa",
    "qa-engineer",
    "security-review",
    "security-reviewer",
    "technical-feasibility",
    "threat-modeling-specialist",
    "ux-ui-design",
    "ux-ui-designer",
)
_SUPPORT_PATH = re.compile(
    r"(?<![a-z0-9_./-])"
    r"((?:references|assets)/(?:[a-z0-9][a-z0-9.-]*/)*"
    r"[a-z0-9][a-z0-9.-]*\.(?:md|mmd|toml|yaml))"
)


def host_name(host: str) -> str:
    """Validate one concrete supported host and return its display name."""
    if host not in SUPPORTED_HOSTS:
        raise LibraryError(f"unsupported host: {host}; supported: {', '.join(SUPPORTED_HOSTS)}")
    return _HOST_LABELS[host]


def host_executable(host: str) -> str:
    """Return the local CLI executable name for a supported host."""
    host_name(host)
    return {"antigravity": "agy", "cursor": "agent"}.get(host, host)


def default_host_home(host: str = "codex") -> Path:
    """Resolve native user customization home for each supported host."""
    host_name(host)
    if host == "antigravity":
        override = os.environ.get("ANTIGRAVITY_HOME")
        return (
            Path(override).expanduser()
            if override
            else (Path.home() / ".gemini" / "config").expanduser()
        )
    if host == "gemini":
        return Path(os.environ.get("GEMINI_CLI_HOME") or Path.home()).expanduser() / ".gemini"
    variable = {
        "codex": "CODEX_HOME",
        "claude": "CLAUDE_CONFIG_DIR",
        "cursor": "CURSOR_CONFIG_DIR",
    }[host]
    return Path(os.environ.get(variable) or Path.home() / f".{host}").expanduser()


def _resource_bytes(parts: tuple[str, ...]) -> bytes:
    resource = resources.files("agent_workflows").joinpath("library", *parts)
    return resource.read_bytes()


def _coordinator_skill(host: str) -> bytes:
    contents = _resource_bytes(("codex", "SKILL.md"))
    text = contents.decode("utf-8").replace("\r\n", "\n")
    if host == "codex":
        return contents
    text = text.replace("name: 172x\n", "name: 172x-agents\n")
    requirements = (
        _resource_bytes(("hosts", "requirements.md")).decode("utf-8").replace("\r\n", "\n")
    )
    text = text.replace("## Commands\n", f"{requirements}\n## Commands\n")
    return text.encode("utf-8")


def _skill_metadata(display_name: str, description: str, default_prompt: str) -> bytes:
    return (
        "interface:\n"
        f"  display_name: {json.dumps(display_name)}\n"
        f"  short_description: {json.dumps(description)}\n"
        f"  default_prompt: {json.dumps(default_prompt)}\n"
    ).encode()


def _agent_skill(agent: LibraryItem) -> bytes:
    """Render one portable direct-use specialist skill using relative links."""
    skill_name = f"172x-{agent.id}"
    title = agent.name.removesuffix(" Agent")
    tier_note = f" Recommended model tier: `{agent.model_tier}`." if agent.model_tier else ""
    return (
        f"---\nname: {skill_name}\ndescription: {json.dumps(f'172X {title}: {agent.description}')}\n---\n\n"
        f"# 172X · {title}\n\n"
        f"Direct 172X specialist.{tier_note} Before responding, read "
        f"`../172x-agents/references/agents/{agent.relative_path}` completely and apply it to the "
        "user's request. Resolve any `references/` or `assets/` path named there under "
        "`../172x-agents/` only when activated by the task. Follow its evidence, handoff, and "
        "boundary rules without claiming unrun checks or external actions.\n"
    ).encode()


def _claude_subagent(agent: LibraryItem) -> bytes:
    """Render one native Claude Code custom subagent with explicit model tier."""
    model = _CLAUDE_MODELS.get(agent.model_tier, "sonnet")
    return (
        f"---\nname: 172x-{agent.id}\n"
        f"description: {json.dumps(agent.description)}\n"
        f"model: {model}\n---\n\n"
        f"Read `../skills/172x-agents/references/agents/{agent.relative_path}` completely and "
        "apply its operating contract. Resolve named `references/` and `assets/` under "
        "`../skills/172x-agents/` only when activated by the task. Return the compact handoff "
        "envelope and never claim unrun checks or unperformed external actions.\n"
    ).encode()


def workflow_skill_title(workflow_id: str) -> str:
    """Return the short display label for one direct native workflow skill."""
    titles = {
        "fast": "Fast Lane",
        "dev": "Dev",
        "dev-loop": "Dev Loop",
        "product": "Product Delivery",
    }
    return titles.get(workflow_id, workflow_id.replace("-", " ").title())


def _workflow_skill(workflow: LibraryItem) -> bytes:
    """Render one portable direct workflow skill using relative links."""
    title = workflow_skill_title(workflow.id)
    skill_name = f"172x-{workflow.id}"
    return (
        f"---\nname: {skill_name}\ndescription: {json.dumps(f'172X {title}: {workflow.description}')}\n---\n\n"
        f"# 172X · {title}\n\n"
        f"Run the `{workflow.id}` workflow for the user's current task. Before delegating, read "
        "`../172x-agents/SKILL.md` and `../172x-agents/references/workflows/"
        f"{workflow.relative_path}` completely. Honor model tiers, resource budgets, and human "
        "gates; if the task is missing, ask for it first.\n"
    ).encode()


def _workflow_composer_skill() -> bytes:
    """Render the portable skill that authors concise project-owned workflow Markdown."""
    return (
        "---\nname: 172x-workflow-composer\n"
        "description: Create or revise a project-owned 172X workflow from the installed role "
        "catalog without adding a workflow runtime.\n---\n\n"
        "# 172X · Workflow Composer\n\n"
        "Create a concise project-owned workflow under `.172x/workflows/<workflow-id>.md` using "
        "`../172x-agents/assets/custom-workflow-template.md`.\n\n"
        "1. Read `../172x-agents/SKILL.md` and inspect `../172x-agents/references/agents/` to "
        "select only shipped roles needed for the goal.\n"
        "2. Propose a risk-tiered flow with model tiers, <= 2 return cycles, and explicit human "
        "gates; obtain approval before writing.\n"
        "3. Validate with `agents workflows --target .` and `agents show <workflow-id> --target .`.\n"
    ).encode()


def _copy_resource_tree(resource: Traversable, destination: Path) -> dict[Path, bytes]:
    """Copy one complete bundled resource tree for a full installation."""
    files: dict[Path, bytes] = {}
    for source in resource.iterdir():
        if source.is_dir():
            files.update(_copy_resource_tree(source, destination / source.name))
        elif source.is_file():
            files[destination / source.name] = source.read_bytes()
    return files


def _support_paths(body: str) -> set[Path]:
    """Return explicit rooted reference and asset paths from canonical Markdown."""
    return {Path(match) for match in _SUPPORT_PATH.findall(body)}


def _transitive_support_files(items: list[LibraryItem], destination: Path) -> dict[Path, bytes]:
    """Resolve the deterministic reference/asset closure for a focused installation."""
    pending = sorted(
        {path for item in items for path in _support_paths(item.body)},
        key=lambda path: path.as_posix(),
    )
    visited: set[Path] = set()
    files: dict[Path, bytes] = {}
    while pending:
        relative = pending.pop(0)
        if relative in visited:
            continue
        if relative.parts[0] not in {"references", "assets"}:
            raise LibraryError(f"unsupported installed support path: {relative.as_posix()}")
        try:
            contents = _resource_bytes(relative.parts)
        except (FileNotFoundError, IsADirectoryError) as error:
            raise LibraryError(
                f"canonical support path does not resolve: {relative.as_posix()}"
            ) from error
        try:
            body = contents.decode("utf-8")
        except UnicodeDecodeError as error:
            raise LibraryError(
                f"canonical support path is not UTF-8 text: {relative.as_posix()}"
            ) from error
        files[destination / relative] = contents
        visited.add(relative)
        discovered = _support_paths(body) - visited - set(pending)
        pending.extend(discovered)
        pending.sort(key=lambda path: path.as_posix())
    return files


def item_support_paths(item: LibraryItem) -> tuple[str, ...]:
    """Return sorted transitive conditional reference/asset paths for one canonical item."""
    files = _transitive_support_files([item], Path())
    return tuple(sorted(path.as_posix() for path in files))


def _workflow_agent_ids(workflow: LibraryItem) -> set[str]:
    """Return the canonical role IDs declared by one workflow without interpreting its flow."""
    match = re.search(
        r"^## Participating agents\s*$([\s\S]*?)(?=^## |\Z)", workflow.body, re.MULTILINE
    )
    return set(re.findall(r"`([a-z0-9-]+)`", match.group(1) if match else ""))


def _selected_library_items(
    only: tuple[str, ...],
) -> tuple[list[LibraryItem], list[LibraryItem]]:
    """Resolve a focused install into bundled capabilities and workflow dependencies."""
    agents = load_library("agents")
    workflows = load_library("workflows")
    if not only:
        return agents, workflows

    agents_by_id = {agent.id: agent for agent in agents}
    workflows_by_id = {workflow.id: workflow for workflow in workflows}
    selected_agents: set[str] = set()
    selected_workflows: set[str] = set()
    unknown: list[str] = []
    for item_id in dict.fromkeys(only):
        if item_id in agents_by_id:
            selected_agents.add(item_id)
        elif item_id in workflows_by_id:
            selected_workflows.add(item_id)
        else:
            unknown.append(item_id)
    if unknown:
        available = ", ".join([*agents_by_id, *workflows_by_id])
        raise LibraryError(
            f"unknown 172X capability ID: {', '.join(unknown)}; available: {available}"
        )
    for workflow_id in selected_workflows:
        selected_agents.update(_workflow_agent_ids(workflows_by_id[workflow_id]))
    return (
        [agent for agent in agents if agent.id in selected_agents],
        [workflow for workflow in workflows if workflow.id in selected_workflows],
    )


def _skill_bundle_files(
    skill_root: Path,
    agents: list[LibraryItem],
    workflows: list[LibraryItem],
    *,
    only: tuple[str, ...],
    coordinator_bytes: bytes,
    include_openai_yaml: bool,
) -> dict[Path, bytes]:
    """Assemble the portable skill tree rooted at skill_root."""
    files: dict[Path, bytes] = {skill_root / "172x-agents/SKILL.md": coordinator_bytes}
    if include_openai_yaml:
        files[skill_root / "172x-agents/agents/openai.yaml"] = _resource_bytes(
            ("codex", "agents", "openai.yaml")
        )
    if not only:
        composer_root = skill_root / "172x-workflow-composer"
        files[composer_root / "SKILL.md"] = _workflow_composer_skill()
        if include_openai_yaml:
            files[composer_root / "agents/openai.yaml"] = _skill_metadata(
                "172X · Workflow Composer",
                "Compose a project-owned workflow from the installed 172X roles.",
                "Create a 172X workflow for the current project.",
            )
    for agent in agents:
        files[skill_root / "172x-agents/references/agents" / agent.relative_path] = _resource_bytes(
            ("agents", *Path(agent.relative_path).parts)
        )
    for workflow in workflows:
        files[skill_root / "172x-agents/references/workflows" / workflow.relative_path] = (
            _resource_bytes(("workflows", *Path(workflow.relative_path).parts))
        )
    if only:
        files.update(_transitive_support_files([*agents, *workflows], skill_root / "172x-agents"))
        for common_ref in (
            "references/common/evidence-and-handoff.md",
            "references/common/model-routing.md",
            "references/common/resource-and-workspace-policy.md",
        ):
            files[skill_root / "172x-agents" / common_ref] = _resource_bytes(Path(common_ref).parts)
    else:
        reference_root = resources.files("agent_workflows").joinpath("library", "references")
        files.update(_copy_resource_tree(reference_root, skill_root / "172x-agents/references"))
        asset_root = resources.files("agent_workflows").joinpath("library", "assets")
        files.update(_copy_resource_tree(asset_root, skill_root / "172x-agents/assets"))
    for agent in agents:
        direct_root = skill_root / f"172x-{agent.id}"
        files[direct_root / "SKILL.md"] = _agent_skill(agent)
        if include_openai_yaml:
            title = agent.name.removesuffix(" Agent")
            files[direct_root / "agents/openai.yaml"] = _skill_metadata(
                f"172X · {title}",
                agent.description,
                f"Use the 172X {title} specialist for this task.",
            )
    for workflow in workflows:
        direct_root = skill_root / f"172x-{workflow.id}"
        title = workflow_skill_title(workflow.id)
        files[direct_root / "SKILL.md"] = _workflow_skill(workflow)
        if include_openai_yaml:
            files[direct_root / "agents/openai.yaml"] = _skill_metadata(
                f"172X · {title}",
                workflow.description,
                f"Run the 172X {title} workflow for the current task.",
            )
    return files


def managed_files(
    target: Path | None = None, only: tuple[str, ...] = (), *, host: str = "codex"
) -> dict[Path, bytes]:
    """Return every owned native skill/subagent path and its expected bytes for one host."""
    del target
    host_name(host)
    agents, workflows = _selected_library_items(only)
    files = _skill_bundle_files(
        Path("skills"),
        agents,
        workflows,
        only=only,
        coordinator_bytes=_coordinator_skill(host),
        include_openai_yaml=(host == "codex"),
    )
    if host == "claude":
        for agent in agents:
            files[Path("agents") / f"172x-{agent.id}.md"] = _claude_subagent(agent)
    return dict(sorted(files.items(), key=lambda item: item[0].as_posix()))


def portable_managed_files(only: tuple[str, ...] = ()) -> dict[Path, bytes]:
    """Return a cross-host portable `.agents/skills/` bundle usable by Antigravity, Codex, and Claude."""
    agents, workflows = _selected_library_items(only)
    files = _skill_bundle_files(
        Path(".agents/skills"),
        agents,
        workflows,
        only=only,
        coordinator_bytes=_coordinator_skill("antigravity"),
        include_openai_yaml=False,
    )
    return dict(sorted(files.items(), key=lambda item: item[0].as_posix()))


def _target_directory(target: Path, *, allow_missing: bool = False) -> Path:
    resolved = target.expanduser().resolve()
    if resolved.exists() and not resolved.is_dir():
        raise LibraryError(f"target project is not a directory: {target}")
    if not resolved.exists() and not allow_missing:
        raise LibraryError(f"target project is not a directory: {target}")
    return resolved


def _safe_destination(target: Path, relative: Path) -> Path:
    destination = target / relative
    current = target
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise LibraryError(f"managed path must not be a symlink: {current}")
    return destination


def _legacy_skill_paths(skill_root: Path) -> tuple[Path, ...]:
    paths: list[Path] = []
    for item_id in _LEGACY_SKILL_IDS:
        paths.extend(
            (
                skill_root / f"172x-{item_id}" / "SKILL.md",
                skill_root / f"172x-{item_id}" / "agents/openai.yaml",
            )
        )
    return tuple(paths)


def _install_plan(
    target: Path,
    files: dict[Path, bytes],
    force: bool = False,
    *,
    skill_root: Path = Path("skills"),
) -> list[tuple[Action, Path, bytes]]:
    target = _target_directory(target, allow_missing=True)
    plan: list[tuple[Action, Path, bytes]] = []
    for relative, contents in files.items():
        try:
            destination = _safe_destination(target, relative)
        except LibraryError:
            plan.append(("CONFLICT", relative, contents))
            continue
        if not destination.exists():
            action: Action = "CREATE"
        elif destination.is_file() and destination.read_bytes() == contents:
            action = "UNCHANGED"
        else:
            action = "REPLACE" if force else "CONFLICT"
        plan.append((action, relative, contents))
    for relative in _legacy_skill_paths(skill_root):
        try:
            destination = _safe_destination(target, relative)
        except LibraryError:
            plan.append(("CONFLICT", relative, b""))
            continue
        if destination.exists():
            action = "DELETE" if force else "CONFLICT"
            plan.append((action, relative, b""))
    return plan


def _stale_managed_plan(
    target: Path,
    desired: dict[Path, bytes],
    known: dict[Path, bytes],
    *,
    force: bool = False,
) -> list[tuple[Action, Path, bytes]]:
    """Plan removal of known canonical files excluded by the new selection."""
    target = _target_directory(target, allow_missing=True)
    plan: list[tuple[Action, Path, bytes]] = []
    for relative in sorted(known.keys() - desired.keys(), key=Path.as_posix):
        canonical_contents = known[relative]
        try:
            destination = _safe_destination(target, relative)
        except LibraryError:
            plan.append(("CONFLICT", relative, b""))
            continue
        if not destination.exists():
            continue
        if not destination.is_file():
            plan.append(("CONFLICT", relative, b""))
        elif destination.read_bytes() == canonical_contents or force:
            plan.append(("DELETE", relative, b""))
        else:
            plan.append(("CONFLICT", relative, b""))
    return plan


def _prune_empty_managed_parents(target: Path, deleted: list[Path]) -> None:
    """Remove only empty directories below a deleted `172x-*` managed file."""
    for relative in deleted:
        current = relative.parent
        while any(part.startswith("172x-") for part in current.parts):
            destination = _safe_destination(target, current)
            try:
                destination.rmdir()
            except FileNotFoundError:
                pass
            except OSError:
                break
            current = current.parent


def _conflict_error(plan: list[tuple[Action, Path, bytes]]) -> LibraryError:
    """Name every managed conflict so a user can make an informed force decision."""
    conflicts = [path.as_posix() for action, path, _ in plan if action == "CONFLICT"]
    return LibraryError(
        "installation has conflicts in managed paths: "
        + ", ".join(conflicts)
        + "; rerun with --force only if replacing or removing those 172X-managed files is intended"
    )


def install_plan(
    target: Path, force: bool = False, only: tuple[str, ...] = (), *, host: str = "codex"
) -> list[tuple[Action, Path, bytes]]:
    """Return the complete installation plan for one native host."""
    desired = managed_files(target, only, host=host)
    plan = _install_plan(target, desired, force=force)
    plan.extend(_stale_managed_plan(target, desired, managed_files(target, host=host), force=force))
    return plan


def _apply_plan(
    target: Path, plan: list[tuple[Action, Path, bytes]], *, dry_run: bool
) -> list[tuple[Action, Path, bytes]]:
    if any(action == "CONFLICT" for action, _, _ in plan):
        raise _conflict_error(plan)
    if dry_run:
        return plan
    deleted: list[Path] = []
    for action, relative, contents in plan:
        if action == "UNCHANGED":
            continue
        destination = _safe_destination(target, relative)
        if action == "DELETE":
            destination.unlink()
            deleted.append(relative)
            continue
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(contents)
    _prune_empty_managed_parents(target, deleted)
    return plan


def install_host(
    target: Path,
    dry_run: bool = False,
    force: bool = False,
    only: tuple[str, ...] = (),
    *,
    host: str = "codex",
) -> list[tuple[Action, Path, bytes]]:
    """Plan first, then write only owned paths when the complete plan is safe."""
    resolved = _target_directory(target, allow_missing=True)
    plan = install_plan(resolved, force=force, only=only, host=host)
    return _apply_plan(resolved, plan, dry_run=dry_run)


def install_portable(
    target: Path,
    dry_run: bool = False,
    force: bool = False,
    only: tuple[str, ...] = (),
) -> list[tuple[Action, Path, bytes]]:
    """Install a cross-platform `.agents/skills/` bundle inside a workspace."""
    resolved = _target_directory(target, allow_missing=True)
    desired = portable_managed_files(only)
    plan = _install_plan(resolved, desired, force=force, skill_root=Path(".agents/skills"))
    plan.extend(_stale_managed_plan(resolved, desired, portable_managed_files(), force=force))
    return _apply_plan(resolved, plan, dry_run=dry_run)


def _uninstall_roots(only: tuple[str, ...], *, host: str = "codex") -> tuple[Path, ...]:
    """Return exact global Forge skill/subagent paths owned by an uninstall request."""
    agent_ids = {agent.id for agent in load_library("agents")}
    direct_ids = {
        *agent_ids,
        *(workflow.id for workflow in load_library("workflows")),
        "workflow-composer",
    }
    unknown = [item_id for item_id in dict.fromkeys(only) if item_id not in direct_ids]
    if unknown:
        available = ", ".join(sorted(direct_ids))
        raise LibraryError(
            f"unknown 172X capability ID: {', '.join(unknown)}; available: {available}"
        )
    selected = tuple(dict.fromkeys(only)) if only else tuple(sorted(direct_ids))
    roots = [Path("skills") / f"172x-{item_id}" for item_id in selected]
    if not only:
        roots.insert(0, Path("skills/172x-agents"))
    if host == "claude":
        for item_id in selected:
            if item_id in agent_ids:
                roots.append(Path("agents") / f"172x-{item_id}.md")
    return tuple(roots)


def _managed_root_is_safe(target: Path, root: Path, expected: dict[Path, bytes]) -> bool:
    """Accept only an unmodified, non-symlinked file or directory made of known Forge bytes."""
    destination = _safe_destination(target, root)
    if destination.is_symlink():
        return False
    if destination.is_file():
        return root in expected and destination.read_bytes() == expected[root]
    if not destination.is_dir():
        return False
    for path in destination.rglob("*"):
        if path.is_symlink():
            return False
        if path.is_dir():
            continue
        relative = path.relative_to(target)
        if (
            not path.is_file()
            or relative not in expected
            or path.read_bytes() != expected[relative]
        ):
            return False
    return True


def uninstall_plan(
    target: Path, force: bool = False, only: tuple[str, ...] = (), *, host: str = "codex"
) -> list[tuple[Action, Path, bytes]]:
    """Plan removal of exact Forge skill/subagent roots without touching unrelated content."""
    target = _target_directory(target, allow_missing=True)
    expected = managed_files(host=host)
    plan: list[tuple[Action, Path, bytes]] = []
    for root in _uninstall_roots(only, host=host):
        try:
            destination = _safe_destination(target, root)
        except LibraryError:
            plan.append(("CONFLICT", root, b""))
            continue
        if not destination.exists():
            plan.append(("UNCHANGED", root, b""))
        elif destination.is_symlink():
            plan.append(("CONFLICT", root, b""))
        elif _managed_root_is_safe(target, root, expected) or force:
            plan.append(("DELETE", root, b""))
        else:
            plan.append(("CONFLICT", root, b""))
    return plan


def uninstall_host(
    target: Path,
    dry_run: bool = False,
    force: bool = False,
    only: tuple[str, ...] = (),
    *,
    host: str = "codex",
) -> list[tuple[Action, Path, bytes]]:
    """Remove global Forge skills while preserving unrelated host content."""
    target = _target_directory(target, allow_missing=True)
    plan = uninstall_plan(target, force=force, only=only, host=host)
    if any(action == "CONFLICT" for action, _, _ in plan):
        conflicts = ", ".join(path.as_posix() for action, path, _ in plan if action == "CONFLICT")
        raise LibraryError(
            "uninstall has conflicts in managed paths: "
            + conflicts
            + "; rerun with --force only if removing those exact 172X paths is intended"
        )
    if dry_run:
        return plan
    for action, root, _ in plan:
        if action == "DELETE":
            destination = _safe_destination(target, root)
            if destination.is_dir():
                shutil.rmtree(destination)
            elif destination.is_file():
                destination.unlink()
    return plan


def integration_current(target: Path, *, host: str = "codex") -> bool:
    try:
        return all(action == "UNCHANGED" for action, _, _ in install_plan(target, host=host))
    except LibraryError:
        return False


def installed_capability_ids(target: Path, *, host: str = "codex") -> tuple[str, ...]:
    """Return current globally installed direct capabilities, including valid focused installs."""
    try:
        home = _target_directory(target)
        coordinator = managed_files(only=("engineer",), host=host)[
            Path("skills/172x-agents/SKILL.md")
        ]
        coordinator_path = home / "skills/172x-agents/SKILL.md"
        if (
            not coordinator_path.is_file()
            or coordinator_path.is_symlink()
            or coordinator_path.read_bytes() != coordinator
        ):
            return ()
        current: list[str] = []
        for item in (*load_library("agents"), *load_library("workflows")):
            expected = managed_files(only=(item.id,), host=host)
            if all(action == "UNCHANGED" for action, _, _ in _install_plan(home, expected)):
                current.append(item.id)
        return tuple(current)
    except LibraryError:
        return ()


def workflow_integration_current(target: Path, workflow_id: str, *, host: str = "codex") -> bool:
    """Return whether one installed workflow and its declared roles are current."""
    try:
        files = managed_files(only=(workflow_id,), host=host)
        return all(action == "UNCHANGED" for action, _, _ in _install_plan(target, files))
    except LibraryError:
        return False


def select_workflow(target: Path, workflow_id: str, *, host: str = "codex") -> Path:
    """Persist one validated bundled workflow ID; this is selection, not run state."""
    target = _target_directory(target)
    find_item("workflows", workflow_id)
    if not workflow_integration_current(default_host_home(host), workflow_id, host=host):
        raise LibraryError(
            f"{host_name(host)} integration is not current; run: agents install {host}"
        )
    relative = Path(".172x/active-workflow")
    destination = _safe_destination(target, relative)
    ensure_activation_is_locally_ignored(target)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(f"{workflow_id}\n", encoding="utf-8")
    return destination


def active_workflow(target: Path) -> str | None:
    target = _target_directory(target)
    path = target / ".172x/active-workflow"
    if not path.exists() or path.is_symlink():
        return None
    value = path.read_text(encoding="utf-8")
    if not value.endswith("\n") or value.count("\n") != 1:
        return None
    try:
        find_item("workflows", value[:-1])
    except LibraryError:
        return None
    return value[:-1]


def launch_host(
    target: Path, workflow_id: str, options: tuple[str, ...] = (), *, host: str = "codex"
) -> None:
    """Launch a concrete native CLI interactively without executing workflow steps."""
    host_name(host)
    find_item("workflows", workflow_id)
    executable = host_executable(host)
    if shutil.which(executable) is None:
        raise FileNotFoundError(f"The '{executable}' executable was not found on PATH.")
    if host == "codex":
        prompt = f"$172x-{workflow_id}. Ask me for the task or idea if it is not already clear."
        prompt_args = [prompt]
    elif host in {"claude", "cursor"}:
        prompt_args = [f"/172x-{workflow_id}"]
    elif host == "antigravity":
        prompt = (
            f"Activate the 172x-{workflow_id} skill and follow it for the current task. "
            "Ask me for the task or idea if it is not already clear."
        )
        prompt_args = [prompt]
    else:
        prompt = (
            f"Activate the 172x-{workflow_id} skill and follow it for the current task. "
            "Ask me for the task or idea if it is not already clear."
        )
        prompt_args = ["--prompt-interactive", prompt]
    subprocess.run([executable, *options, *prompt_args], cwd=target, shell=False, check=False)
