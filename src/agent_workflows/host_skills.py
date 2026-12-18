"""Deterministic native skill installation and launch for supported coding hosts."""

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
from .profiles import SUPPORTED_HOSTS, ensure_activation_is_locally_ignored, host_executable

Action = Literal["CREATE", "UNCHANGED", "CONFLICT", "REPLACE", "DELETE"]


def host_name(host: str) -> str:
    """Validate one concrete supported host and return its display name."""
    if host not in SUPPORTED_HOSTS:
        raise LibraryError(f"unsupported host: {host}; supported: {', '.join(SUPPORTED_HOSTS)}")
    return {
        "codex": "Codex",
        "claude": "Claude Code",
        "gemini": "Gemini CLI",
        "cursor": "Cursor",
    }[host]


def default_host_home(host: str = "codex") -> Path:
    """Resolve native user storage; Gemini's override is the parent of `.gemini`."""
    host_name(host)
    if host == "gemini":
        return Path(os.environ.get("GEMINI_CLI_HOME") or Path.home()).expanduser() / ".gemini"
    variable = {
        "codex": "CODEX_HOME",
        "claude": "CLAUDE_CONFIG_DIR",
        "cursor": "CURSOR_CONFIG_DIR",
    }[host]
    return Path(os.environ.get(variable) or Path.home() / f".{host}").expanduser()


def _project_skill(contents: bytes, host: str) -> bytes:
    """Adapt only native wrapper instructions, keeping canonical sources byte-identical."""
    host_name(host)
    if host == "codex":
        return contents
    root = {
        "claude": "${CLAUDE_CONFIG_DIR:-$HOME/.claude}",
        "gemini": "${GEMINI_CLI_HOME:-$HOME}/.gemini",
        "cursor": "${CURSOR_CONFIG_DIR:-$HOME/.cursor}",
    }[host]
    return (
        contents.decode()
        .replace("$CODEX_HOME", root)
        .replace("global Codex skills", f"global {host_name(host)} skills")
        .replace("`.codex/config.toml`", "host settings")
        .encode()
    )


def _coordinator_skill(host: str) -> bytes:
    contents = _resource_bytes(("codex", "SKILL.md"))
    if host == "codex":
        return contents
    invocation = "/172x-agents" if host in {"claude", "cursor"} else "Use the 172x-agents skill to"
    text = contents.decode().replace("name: 172x\n", "name: 172x-agents\n")
    text = text.replace("specialist Codex agents", f"specialist {host_name(host)} agents")
    text = text.replace("$172x", invocation)
    text = text.replace(
        "matching 172X custom agent",
        "host-native agent supplied with the matching canonical 172X role",
    )
    text = text.replace(
        "use `/skills` and choose a dedicated `172X · …` workflow or specialist skill instead.",
        "invoke `/172x-<capability-id>` instead."
        if host in {"claude", "cursor"}
        else "ask Gemini to activate the dedicated `172x-<capability-id>` skill instead.",
    )
    requirements = _resource_bytes(("hosts", "requirements.md")).decode()
    text = text.replace("## Commands\n", f"{requirements}\n## Commands\n")
    return text.encode()


_RENAMED_AGENT_IDS = (
    "backend-architecture",
    "backend-implementation",
    "backend-review",
    "brief",
    "coding",
    "design-architecture-review",
    "discovery",
    "frontend-implementation",
    "frontend-review",
    "market-research",
    "pr-review",
    "product-specification",
    "qa",
    "security-review",
    "ux-ui-design",
)
_SUPPORT_PATH = re.compile(
    r"(?<![a-z0-9_./-])"
    r"((?:references|assets)/(?:[a-z0-9][a-z0-9.-]*/)*"
    r"[a-z0-9][a-z0-9.-]*\.(?:md|mmd|toml|yaml))"
)


def _resource_bytes(parts: tuple[str, ...]) -> bytes:
    resource = resources.files("agent_workflows").joinpath("library", *parts)
    return resource.read_bytes()


def _skill_metadata(display_name: str, description: str, default_prompt: str) -> bytes:
    return (
        "interface:\n"
        f"  display_name: {json.dumps(display_name)}\n"
        f"  short_description: {json.dumps(description)}\n"
        f"  default_prompt: {json.dumps(default_prompt)}\n"
    ).encode()


def _agent_skill(agent: LibraryItem) -> bytes:
    """Render one direct-use native Codex skill backed by canonical agent Markdown."""
    skill_name = f"172x-{agent.id}"
    title = agent.name.removesuffix(" Agent")
    return (
        f"---\nname: {skill_name}\ndescription: {json.dumps(f'172X {title}: {agent.description}')}\n---\n\n"
        f"# 172X · {title}\n\n"
        "You are using this 172X specialist directly, not running a workflow. Before responding, read "
        f"`$CODEX_HOME/skills/172x-agents/references/agents/{agent.relative_path}` completely and apply its "
        "instructions to the user's current request. Resolve any `references/` or `assets/` path named "
        "there within `$CODEX_HOME/skills/172x-agents/`. Deliver that specialist's observable result and "
        "honor its evidence, handoff, and boundary rules. Do not claim that another agent, a provider, "
        "or a human completed an action unless it actually occurred.\n"
    ).encode()


def workflow_skill_title(workflow_id: str) -> str:
    """Return the short display label for one direct native workflow skill."""
    titles = {
        "dev": "Dev",
        "dev-loop": "Dev Loop",
        "idea-to-build": "Idea to Build",
        "idea-to-product": "Idea to Product",
    }
    return titles.get(workflow_id, workflow_id.replace("-", " ").title())


def _workflow_title(workflow: LibraryItem) -> str:
    """Return a compact native-picker label for one bundled workflow."""
    return workflow_skill_title(workflow.id)


def _workflow_skill(workflow: LibraryItem) -> bytes:
    """Render a one-click native Codex workflow skill that uses the shared coordinator."""
    title = _workflow_title(workflow)
    skill_name = f"172x-{workflow.id}"
    return (
        f"---\nname: {skill_name}\ndescription: {json.dumps(f'172X {title}: {workflow.description}')}\n---\n\n"
        f"# 172X · {title}\n\n"
        f"Run the `{workflow.id}` workflow for the user's current task. Before any delegation, read "
        "`$CODEX_HOME/skills/172x-agents/SKILL.md` and then read "
        f"`$CODEX_HOME/skills/172x-agents/references/workflows/{workflow.relative_path}` completely. Apply the "
        "coordinator rules and execute this selected workflow immediately; do not ask the user to "
        "choose a workflow again. If the task or idea is missing, ask for it before delegation.\n"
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
    target: Path | None, only: tuple[str, ...]
) -> tuple[list[LibraryItem], list[LibraryItem]]:
    """Resolve a focused global install into bundled capabilities and workflow dependencies."""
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


def _workflow_composer_skill() -> bytes:
    """Render the direct native skill that authors project-owned workflow Markdown."""
    return b"""---
name: 172x-workflow-composer
description: Create or revise a project-owned 172X workflow from the installed role catalog without adding a workflow runtime.
---

# 172X \xc2\xb7 Workflow Composer

Create a reviewable project-owned workflow, not an executable workflow engine.

1. Read `$CODEX_HOME/skills/172x-agents/SKILL.md`, then inspect `$CODEX_HOME/skills/172x-agents/references/agents/` to select only shipped roles needed for the user's goal.
2. Propose a concise flow with required handoffs, safe parallel work, feedback limits, and explicit human gates. Do not let an implementation role approve its own work. Do not invent agents, external actions, or a runtime.
3. Before writing, show the user the proposed workflow ID, title, participating roles, flow, feedback loops, and human gates. Require explicit approval when overwriting an existing project workflow.
4. After approval, create one Markdown file at `.172x/workflows/<workflow-id>.md`, using `$CODEX_HOME/skills/172x-agents/assets/workflows/custom-workflow-template.md`. The ID must be lowercase kebab-case and unique across bundled and project workflows. Fill every required section with concrete content.
5. Validate the result with `agents workflows --target .` and inspect it with `agents show <workflow-id> --target .`. In v0.1, project-owned workflows are local authoring, listing, and inspection material only; they are not selectable or runnable through the global Codex skills.

Never write bundled library files, `.codex/config.toml`, credentials, or arbitrary workflow graphs. Do not activate, run, or claim a picker entry for the project-owned workflow.
"""


def managed_files(
    target: Path | None = None, only: tuple[str, ...] = (), *, host: str = "codex"
) -> dict[Path, bytes]:
    """Return every owned native skill path and its expected bytes for one host."""
    host_name(host)
    agents, workflows = _selected_library_items(target, only)
    skill_root = Path("skills")
    files: dict[Path, bytes] = {
        skill_root / "172x-agents/SKILL.md": _resource_bytes(("codex", "SKILL.md")),
        skill_root / "172x-agents/agents/openai.yaml": _resource_bytes(
            ("codex", "agents", "openai.yaml")
        ),
    }
    if not only:
        composer_root = skill_root / "172x-workflow-composer"
        files[composer_root / "SKILL.md"] = _workflow_composer_skill()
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
    else:
        reference_root = resources.files("agent_workflows").joinpath("library", "references")
        files.update(_copy_resource_tree(reference_root, skill_root / "172x-agents/references"))
        asset_root = resources.files("agent_workflows").joinpath("library", "assets")
        files.update(_copy_resource_tree(asset_root, skill_root / "172x-agents/assets"))
    for agent in agents:
        direct_root = skill_root / f"172x-{agent.id}"
        files[direct_root / "SKILL.md"] = _agent_skill(agent)
        files[direct_root / "agents/openai.yaml"] = _skill_metadata(
            f"172X · {agent.name.removesuffix(' Agent')}",
            agent.description,
            f"Use the 172X {agent.name.removesuffix(' Agent')} specialist for this task.",
        )
    for workflow in workflows:
        direct_root = skill_root / f"172x-{workflow.id}"
        title = _workflow_title(workflow)
        files[direct_root / "SKILL.md"] = _workflow_skill(workflow)
        files[direct_root / "agents/openai.yaml"] = _skill_metadata(
            f"172X · {title}",
            workflow.description,
            f"Run the 172X {title} workflow for the current task.",
        )
    files[skill_root / "172x-agents/SKILL.md"] = _coordinator_skill(host)
    if host != "codex":
        files = {
            path: _project_skill(contents, host) if path.name == "SKILL.md" else contents
            for path, contents in files.items()
            if path.name != "openai.yaml"
        }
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


def _install_plan(
    target: Path, files: dict[Path, bytes], force: bool = False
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
    for relative in _renamed_agent_paths():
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
    """Remove only empty directories below a deleted `skills/172x-*` file."""
    for relative in deleted:
        current = relative.parent
        while (
            len(current.parts) >= 2
            and current.parts[0] == "skills"
            and current.parts[1].startswith("172x-")
        ):
            destination = _safe_destination(target, current)
            try:
                destination.rmdir()
            except FileNotFoundError:
                pass
            except OSError:
                break
            current = current.parent


def _renamed_agent_paths() -> tuple[Path, ...]:
    """Return former global skill paths removed during an explicit refresh."""
    paths: list[Path] = []
    for agent_id in _RENAMED_AGENT_IDS:
        paths.extend(
            (
                Path("skills") / f"172x-{agent_id}" / "SKILL.md",
                Path("skills") / f"172x-{agent_id}" / "agents/openai.yaml",
            )
        )
    return tuple(paths)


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


def install_host(
    target: Path,
    dry_run: bool = False,
    force: bool = False,
    only: tuple[str, ...] = (),
    *,
    host: str = "codex",
) -> list[tuple[Action, Path, bytes]]:
    """Plan first, then write only owned paths when the complete plan is safe."""
    target = _target_directory(target, allow_missing=True)
    plan = install_plan(target, force=force, only=only, host=host)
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


def _uninstall_roots(only: tuple[str, ...]) -> tuple[Path, ...]:
    """Return exact global Forge skill directories owned by an uninstall request."""
    direct_ids = {
        *(agent.id for agent in load_library("agents")),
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
    return tuple(roots)


def _managed_root_is_safe(target: Path, root: Path, expected: dict[Path, bytes]) -> bool:
    """Accept only an unmodified, non-symlinked directory made of known Forge files."""
    destination = _safe_destination(target, root)
    if not destination.is_dir() or destination.is_symlink():
        return False
    for path in destination.rglob("*"):
        if path.is_symlink() or path.is_dir():
            if path.is_symlink():
                return False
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
    """Plan removal of exact Forge skill roots without touching other host skills."""
    target = _target_directory(target, allow_missing=True)
    expected = managed_files(host=host)
    plan: list[tuple[Action, Path, bytes]] = []
    for root in _uninstall_roots(only):
        try:
            destination = _safe_destination(target, root)
        except LibraryError:
            plan.append(("CONFLICT", root, b""))
            continue
        if not destination.exists():
            plan.append(("UNCHANGED", root, b""))
        elif destination.is_symlink() or not destination.is_dir():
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
            + "; rerun with --force only if removing those exact 172X skill directories is intended"
        )
    if dry_run:
        return plan
    for action, root, _ in plan:
        if action == "DELETE":
            shutil.rmtree(_safe_destination(target, root))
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
        coordinator = managed_files(only=("principal-architect",), host=host)[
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
    """Return whether one installed workflow and its declared roles are current.

    A focused installation deliberately owns only the selected workflow and the
    specialists it names. A complete installation also satisfies this subset.
    """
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
    elif host in {"claude", "cursor"}:
        prompt = f"/172x-{workflow_id}"
    else:
        prompt = (
            f"Activate the 172x-{workflow_id} skill and follow it for the current task. "
            "Ask me for the task or idea if it is not already clear."
        )
    prompt_args = ["--prompt-interactive", prompt] if host == "gemini" else [prompt]
    subprocess.run([executable, *options, *prompt_args], cwd=target, shell=False, check=False)
