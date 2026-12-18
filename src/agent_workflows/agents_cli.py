"""Standalone and pluggable command group for 172X Agents."""

from __future__ import annotations

import json
import os
import shutil
import sys
from dataclasses import replace
from pathlib import Path
from typing import Annotated, cast

import typer

from .codex import launch_codex
from .host_skills import (
    active_workflow,
    default_host_home,
    host_executable,
    host_name,
    install_host,
    install_portable,
    installed_capability_ids,
    item_support_paths,
    launch_host,
    select_workflow,
    uninstall_host,
    workflow_integration_current,
)
from .library import (
    MAX_AGENT_CLOSURE_BYTES,
    MAX_AGENT_CORE_BYTES,
    MAX_OPERATIONAL_LIBRARY_BYTES,
    LibraryError,
    _agent_closure_bytes,
    _library_resource,
    agent_domain,
    domains,
    find_item,
    find_workflow,
    load_evaluation_fixtures,
    load_library,
    load_project_workflows,
    load_workflows,
    operational_library_bytes,
    validate_library,
)
from .profiles import (
    SUPPORTED_HOSTS,
    SUPPORTED_LANGUAGES,
    ProjectProfile,
    active_gate_commands,
    capability_rows,
    default_profile,
    ensure_activation_is_locally_ignored,
    language_tools,
    load_profile,
    prerequisite_rows,
    prerequisites_ok,
    write_activation,
)
from .providers import (
    MergeCapabilities,
    MergeGate,
    MergePolicy,
    ReviewerIdentity,
    ReviewerStatus,
    ReviewSubmission,
    SourceControlProvider,
    default_registry,
    source_control_provider,
)
from .providers.config import (
    local_project_config_path,
    shared_project_config_path,
    write_local_project_config,
)
from .refresh import (
    RefreshError,
    ToolLocations,
    find_refresh_source,
    install_editable_with_recovery,
    is_self_refresh,
    resolve_tool_locations,
    run_host_skill_install,
    schedule_self_refresh,
)
from .resources import (
    DEFAULT_MAX_PRODUCT_GB,
    DEFAULT_MAX_WORKTREES,
    DEFAULT_MIN_FREE_GB,
    check_resources,
    gate_digest,
    recommended_env,
    resources_ok,
)


def host_completions(incomplete: str) -> list[str]:
    return [host for host in SUPPORTED_HOSTS if host.startswith(incomplete)]


def _workflow_hint(host: str, workflow_id: str, name: str) -> str:
    if host == "codex":
        return f"In Codex, select 172X · {name.removesuffix(' Workflow')} from /skills."
    if host == "claude":
        return f"In Claude Code, invoke /172x-{workflow_id}."
    if host == "cursor":
        return f"In Cursor Agent chat, invoke /172x-{workflow_id}."
    if host == "antigravity":
        return f"In Antigravity, activate the 172x-{workflow_id} skill."
    return f"In Gemini CLI, ask to activate the 172x-{workflow_id} skill."


class HostOptionGroup(typer.core.TyperGroup):
    """Keep unknown root options for the selected host while preserving normal subcommands."""

    def parse_args(self, ctx: typer._click.core.Context, args: list[str]) -> list[str]:
        remaining = typer._click.core.Command.parse_args(self, ctx, self._root_options_first(args))
        if remaining and remaining[0].startswith("-"):
            ctx._protected_args = []
            ctx.args = remaining
        elif remaining:
            ctx._protected_args, ctx.args = remaining[:1], remaining[1:]
        return ctx.args

    def _root_options_first(self, args: list[str]) -> list[str]:
        """Allow `agents --model X --workflow dev` without swallowing real subcommands."""
        if any(argument in self.commands for argument in args):
            return args
        root_options: list[str] = []
        host_options: list[str] = []
        index = 0
        while index < len(args):
            argument = args[index]
            if argument in {"--workflow", "--target", "--host"} and index + 1 < len(args):
                root_options.extend((argument, args[index + 1]))
                index += 2
                continue
            if (
                argument.startswith(("--workflow=", "--target=", "--host="))
                or argument == "--no-launch"
            ):
                root_options.append(argument)
            else:
                host_options.append(argument)
            index += 1
        return [*root_options, *host_options]


app = typer.Typer(
    help="Install and explore 172X Agents.",
    cls=HostOptionGroup,
    invoke_without_command=True,
    context_settings={"allow_extra_args": True, "ignore_unknown_options": True},
)
install_app = typer.Typer(help="Install global 172X Forge capabilities for a supported host.")
uninstall_app = typer.Typer(help="Remove global 172X Forge capabilities from a supported host.")
github_app = typer.Typer(
    help="Inspect guarded dev-loop pull-request gates and perform guarded merges."
)
resources_app = typer.Typer(
    help="Check disk/worktree budgets, shared build-cache env, and gate digests."
)
app.add_typer(install_app, name="install")
app.add_typer(uninstall_app, name="uninstall")
app.add_typer(github_app, name="github")
app.add_typer(resources_app, name="resources")


def _target(target: Path | None) -> Path:
    return target if target is not None else Path.cwd()


def _operational_error(message: str) -> None:
    typer.echo(f"Error: {message}", err=True)
    raise typer.Exit(1)


def _activation_prompt(label: str, default: str) -> str:
    """Collect one provider setting interactively, using a safe default off a TTY."""
    if not sys.stdin.isatty():
        return default
    return cast(str, typer.prompt(label, default=default)).strip()


def _configure_local_provider(target: Path, *, dry_run: bool) -> tuple[str, Path | None]:
    """Initialize repository-local provider settings without writing tracked files."""
    local_path = local_project_config_path(target)
    if local_path is None or local_path.is_file():
        return ("UNCHANGED", local_path) if local_path is not None else ("SKIPPED", None)
    legacy_path = shared_project_config_path(target)
    if legacy_path is None:
        provider_name = _activation_prompt("Source-control provider", "github").casefold()
        base_branch = _activation_prompt("Merge base branch", "main")
        merge_method = _activation_prompt("Merge method (merge/rebase/squash)", "squash")
        reviewer_login = _activation_prompt("Independent reviewer login", "172x-reviewer-bot")
        token_env = _activation_prompt("Reviewer token environment variable", "REVIEWER_GH_TOKEN")
    else:
        provider_name = "github"
        base_branch = "main"
        merge_method = "squash"
        reviewer_login = "172x-reviewer-bot"
        token_env = "REVIEWER_GH_TOKEN"
    if provider_name != "github":
        raise LibraryError(
            f"provider '{provider_name}' is not implemented; supported provider: github"
        )
    return write_local_project_config(
        target,
        provider_name=provider_name,
        base_branch=base_branch,
        merge_method=merge_method,
        reviewer_login=reviewer_login,
        token_env=token_env,
        dry_run=dry_run,
    )


def _github_provider(target: Path) -> SourceControlProvider:
    """Resolve the configured source-control provider for a GitHub command group."""
    provider = source_control_provider(target)
    if provider.key.name != "github":
        raise LibraryError(
            f"this command requires source_control:github; configured provider is "
            f"{provider.key.qualified_name}"
        )
    return provider


def configured_reviewers(target: Path) -> tuple[ReviewerIdentity, ...]:
    """Compatibility facade for the configured provider's reviewer operations."""
    return _github_provider(target).reviews.configured_reviewers(target)


def reviewer_status(target: Path, login: str) -> ReviewerStatus:
    """Compatibility facade for the configured provider's reviewer status operation."""
    return _github_provider(target).reviews.reviewer_status(target, login)


def submit_review(
    target: Path, pr_number: int, reviewer: str, head: str, report: Path
) -> ReviewSubmission:
    """Compatibility facade for provider-neutral review publication."""
    return _github_provider(target).reviews.submit_review(target, pr_number, reviewer, head, report)


def approve_pull_request(
    target: Path, pr_number: int, reviewer: str, head: str, report: Path
) -> ReviewSubmission:
    """Compatibility facade for provider-neutral approval publication."""
    return _github_provider(target).reviews.approve_review(
        target, pr_number, reviewer, head, report
    )


def review_threads(target: Path, pr_number: int) -> list[dict[str, object]]:
    """Compatibility facade for provider-neutral review-thread inspection."""
    return _github_provider(target).change_requests.review_threads(target, pr_number)


def resolve_review_thread(target: Path, pr_number: int, thread_id: str) -> None:
    """Compatibility facade for provider-neutral review-thread resolution."""
    _github_provider(target).change_requests.resolve_review_thread(target, pr_number, thread_id)


def merge_policy(target: Path) -> MergePolicy:
    """Compatibility facade for provider-neutral merge policy loading."""
    return _github_provider(target).merges.merge_policy(target)


def merge_capabilities(target: Path) -> MergeCapabilities:
    """Compatibility facade for live provider merge capabilities."""
    return _github_provider(target).merges.merge_capabilities(target)


def merge_gate(target: Path, pr_number: int) -> MergeGate:
    """Compatibility facade for the provider-neutral guarded merge gate."""
    return _github_provider(target).merges.merge_gate(target, pr_number)


def merge_pull_request(target: Path, pr_number: int) -> tuple[MergeGate, bool]:
    """Compatibility facade for the provider-neutral guarded merge operation."""
    return _github_provider(target).merges.merge_change_request(target, pr_number)


def _refresh_source(start: Path) -> Path:
    """Find the nearest 172X Agents checkout containing the canonical project metadata."""
    try:
        return find_refresh_source(start)
    except RefreshError as error:
        raise LibraryError(str(error)) from error


def _try_resolve_tool_locations(source: Path) -> ToolLocations | None:
    """Resolve uv tool directories when uv is available without failing dry-runs."""
    try:
        return resolve_tool_locations(source)
    except RefreshError:
        return None


def _refresh_editable_cli(source: Path, *, locations: ToolLocations | None = None) -> Path:
    """Replace the user-level CLI tool safely and return its exact installed executable."""
    try:
        resolved = locations or resolve_tool_locations(source)
        if is_self_refresh(resolved):
            raise RefreshError(
                "cannot replace the active uv tool environment while its executable is running; "
                "run 'agents refresh' to hand off safely after process exit"
            )
        return install_editable_with_recovery(source, resolved)
    except RefreshError as error:
        raise LibraryError(str(error)) from error


def _refresh_host_skills(executable: Path, source: Path, home: Path, host: str) -> str:
    """Install skills in a fresh process imported from the newly refreshed checkout."""
    try:
        return run_host_skill_install(executable, source, home, host)
    except RefreshError as error:
        message = str(error).replace(
            f"{host} skill refresh failed:", f"{host_name(host)} skill refresh failed:", 1
        )
        raise LibraryError(message) from error


def _refresh_codex_skills(executable: Path, source: Path, home: Path) -> str:
    """Compatibility entry point for refreshing Codex skills."""
    return _refresh_host_skills(executable, source, home, "codex")


@app.command("refresh")
def refresh(
    host: Annotated[
        str,
        typer.Option(
            "--host",
            help="Host: codex, antigravity, claude, gemini, or cursor.",
            autocompletion=host_completions,
        ),
    ] = "codex",
    source: Annotated[
        Path | None,
        typer.Option(
            "--source",
            help="Local 172x-agents checkout; defaults to the current directory or its parents.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Show the refresh plan without changing the CLI or skills."),
    ] = False,
) -> None:
    """Refresh the editable CLI and one host's global skills from local source."""
    try:
        checkout = _refresh_source(source or Path.cwd())
        name = host_name(host)
        home = default_host_home(host)
        locations = _try_resolve_tool_locations(checkout)
        self_refresh = locations is not None and is_self_refresh(locations)
        if dry_run:
            typer.echo(f"Source: {checkout}")
            typer.echo("Would refresh the editable 'agents' CLI with uv.")
            if self_refresh:
                typer.echo(
                    "Refresh mode: post-exit detached worker handoff (active uv tool executable)."
                )
            typer.echo(f"Would refresh global {name} skills under: {home}")
            return
        if self_refresh and locations is not None:
            scheduled = schedule_self_refresh(checkout, locations, host=host, home=home)
            typer.echo(f"Source: {checkout}")
            typer.echo(
                "Editable 'agents' CLI: scheduled post-exit refresh "
                f"(worker PID {scheduled.worker_pid})"
            )
            typer.echo(f"Global {name} skills will refresh after this process exits under: {home}")
            typer.echo(f"Status log: {scheduled.log_path}")
            return
        executable = _refresh_editable_cli(checkout)
        skill_output = (
            _refresh_codex_skills(executable, checkout, home)
            if host == "codex"
            else _refresh_host_skills(executable, checkout, home, host)
        )
    except (LibraryError, RefreshError) as error:
        _operational_error(str(error))
    typer.echo(f"Source: {checkout}")
    typer.echo("Editable 'agents' CLI: refreshed")
    if skill_output:
        typer.echo(skill_output)


def workflow_id_completions(incomplete: str) -> list[tuple[str, str]]:
    """Complete bundled workflow IDs without writes, network calls, or host startup."""
    normalized = incomplete.casefold()
    return [
        (workflow.id, workflow.description)
        for workflow in load_library("workflows")
        if workflow.id.casefold().startswith(normalized)
    ]


@install_app.callback(invoke_without_command=True)
def install(
    ctx: typer.Context,
) -> None:
    """Install Forge globally once, then activate language contexts per project."""
    if ctx.invoked_subcommand is not None:
        return
    typer.echo("Run: agents install codex|antigravity|claude|gemini|cursor|portable")


@app.callback(context_settings={"allow_extra_args": True, "ignore_unknown_options": True})
def agents(
    ctx: typer.Context,
    host: Annotated[
        str,
        typer.Option(
            "--host",
            help="Host: codex, antigravity, claude, gemini, or cursor.",
            autocompletion=host_completions,
        ),
    ] = "codex",
    workflow: Annotated[
        str | None,
        typer.Option(
            "--workflow",
            help="Select a bundled workflow.",
            autocompletion=workflow_id_completions,
        ),
    ] = None,
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Target project directory.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
    no_launch: Annotated[
        bool,
        typer.Option("--no-launch", help="Select without starting the host."),
    ] = False,
) -> None:
    """Select a workflow when no subcommand has been requested."""
    try:
        host_name(host)
    except LibraryError as error:
        raise typer.BadParameter(str(error), param_hint="--host") from error
    if workflow is None:
        if ctx.args:
            raise typer.BadParameter("Host options require --workflow")
        if no_launch:
            raise typer.BadParameter("--no-launch requires --workflow")
        return
    if ctx.invoked_subcommand is not None:
        raise typer.BadParameter("--workflow cannot be combined with an agents subcommand")
    if no_launch and ctx.args:
        raise typer.BadParameter("Host options cannot be combined with --no-launch")
    try:
        selected = find_item("workflows", workflow)
        select_workflow(_target(target), workflow, host=host)
    except LibraryError as error:
        if "unknown workflow ID" in str(error):
            raise typer.BadParameter(str(error), param_hint="--workflow") from error
        _operational_error(str(error))
    if no_launch:
        typer.echo(f"Active workflow: {workflow}")
        typer.echo(_workflow_hint(host, workflow, selected.name))
        return
    try:
        if host == "codex":
            launch_codex(_target(target), workflow, tuple(ctx.args))
        else:
            launch_host(_target(target), workflow, tuple(ctx.args), host=host)
    except FileNotFoundError as error:
        typer.echo(str(error), err=True)
        typer.echo(f"Active workflow: {workflow}")
        typer.echo(_workflow_hint(host, workflow, selected.name))
        raise typer.Exit(1) from error


@install_app.command("codex")
@install_app.command("antigravity")
@install_app.command("claude")
@install_app.command("gemini")
@install_app.command("cursor")
def install_host_command(
    ctx: typer.Context,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Print the global installation plan without writing files."),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", help="Replace conflicting 172X-managed global skill files."),
    ] = False,
    only: Annotated[
        list[str] | None,
        typer.Option(
            "--only",
            help="Repeat a bundled agent or workflow ID to install only those capabilities.",
        ),
    ] = None,
) -> None:
    """Install all, or selected, Forge capabilities into this host's global skills."""
    try:
        host = ctx.info_name or "codex"
        home = default_host_home(host)
        plan = install_host(home, dry_run=dry_run, force=force, only=tuple(only or ()), host=host)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"{host_name(host)} home: {home}")
    for action, path, _ in plan:
        typer.echo(f"{action} {path.as_posix()}")
    if dry_run:
        typer.echo("No files written.")


@install_app.command("portable")
def install_portable_command(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Workspace directory receiving `.agents/skills/172x-*`.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Print the portable install plan without writing files."),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", help="Replace conflicting 172X-managed portable skill files."),
    ] = False,
    only: Annotated[
        list[str] | None,
        typer.Option(
            "--only",
            help="Repeat a bundled agent or workflow ID to install only those capabilities.",
        ),
    ] = None,
) -> None:
    """Install a cross-host portable `.agents/skills/` bundle inside a workspace."""
    workspace = _target(target)
    try:
        plan = install_portable(workspace, dry_run=dry_run, force=force, only=tuple(only or ()))
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"Portable workspace: {workspace}")
    for action, path, _ in plan:
        typer.echo(f"{action} {path.as_posix()}")
    if dry_run:
        typer.echo("No files written.")


@uninstall_app.command("codex")
@uninstall_app.command("antigravity")
@uninstall_app.command("claude")
@uninstall_app.command("gemini")
@uninstall_app.command("cursor")
def uninstall_host_command(
    ctx: typer.Context,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Print the global removal plan without deleting files."),
    ] = False,
    force: Annotated[
        bool,
        typer.Option("--force", help="Remove modified 172X-managed global skill directories."),
    ] = False,
    only: Annotated[
        list[str] | None,
        typer.Option(
            "--only",
            help="Repeat a direct bundled capability ID to remove only that global skill.",
        ),
    ] = None,
) -> None:
    """Remove all, or selected, Forge capabilities from this host's global skills."""
    try:
        host = ctx.info_name or "codex"
        home = default_host_home(host)
        plan = uninstall_host(home, dry_run=dry_run, force=force, only=tuple(only or ()), host=host)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"{host_name(host)} home: {home}")
    for action, path, _ in plan:
        typer.echo(f"{action} {path.as_posix()}")
    if dry_run:
        typer.echo("No files deleted.")


@app.command("activate")
def activate(
    host: Annotated[
        str,
        typer.Option(
            "--host",
            help="Host: codex, antigravity, claude, gemini, or cursor.",
            autocompletion=host_completions,
        ),
    ] = "codex",
    language: Annotated[
        str,
        typer.Argument(
            help=(
                "Language profile for this project path; supported: "
                f"{', '.join(SUPPORTED_LANGUAGES)}."
            )
        ),
    ] = "python",
    path: Annotated[
        Path,
        typer.Option(
            "--path", help="Repository-relative project path to activate.", file_okay=False
        ),
    ] = Path("."),
    gate: Annotated[
        list[str] | None,
        typer.Option(
            "--gate", help="Repeat an expected gate tool ID; defaults to the language profile."
        ),
    ] = None,
    dry_run: Annotated[
        bool,
        typer.Option("--dry-run", help="Print the local activation change without writing it."),
    ] = False,
    force: Annotated[
        bool, typer.Option("--force", help="Replace an existing activation at this project path.")
    ] = False,
) -> None:
    """Record local gates and initialize repository-local 172X provider settings."""
    try:
        normalized_language = language.casefold()
        selected_gates = tuple(gate or ())
        if not selected_gates:
            available_tools = language_tools(normalized_language)
            prompt = typer.prompt(
                "Expected gate tools (comma-separated)", default=", ".join(available_tools)
            )
            selected_gates = tuple(
                item.strip().casefold() for item in prompt.split(",") if item.strip()
            )
        profile = default_profile(
            host=host, language=normalized_language, gate_tools=selected_gates
        )
        write_activation(Path.cwd(), path, profile, dry_run=True, force=force)
        config_action, config_path = _configure_local_provider(Path.cwd(), dry_run=dry_run)
        action, relative = write_activation(Path.cwd(), path, profile, dry_run=dry_run, force=force)
        exclude = ensure_activation_is_locally_ignored(Path.cwd(), dry_run=dry_run)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"{action} {relative.as_posix()}")
    if config_path is None:
        typer.echo("SKIPPED local Git provider config: target is not a Git repository")
    else:
        typer.echo(f"{config_action} local Git provider config: {config_path}")
    if exclude is not None:
        exclude_action, exclude_path = exclude
        typer.echo(f"{exclude_action} local Git exclude: {exclude_path}")
    typer.echo(
        "No external tools, dependencies, package-manager files, or tracked files were changed."
    )


@github_app.command("review-threads")
def github_review_threads(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Print current GitHub review threads for an open pull request."""
    try:
        threads = review_threads(_target(target), pr_number)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(json.dumps(threads, indent=2, sort_keys=True))


@github_app.command("resolve-thread")
def github_resolve_thread(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    thread_id: Annotated[str, typer.Argument(help="Unresolved GitHub review-thread node ID.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Resolve one independently verified GitHub review thread after repository opt-in."""
    try:
        resolve_review_thread(_target(target), pr_number, thread_id)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"Resolved GitHub review thread {thread_id} on PR #{pr_number}.")


@github_app.command("reviewers")
def github_reviewers(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """List committed GitHub reviewers without printing token values."""
    try:
        reviewers = configured_reviewers(_target(target))
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo("Configured GitHub reviewers:")
    for reviewer in reviewers:
        state = "token set" if os.environ.get(reviewer.token_env) else "token missing"
        typer.echo(f"- {reviewer.login} (token_env={reviewer.token_env}; {state})")


@github_app.command("reviewer-status")
def github_reviewer_status(
    reviewer: Annotated[str, typer.Option("--reviewer", help="Configured reviewer login.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Verify a configured reviewer token's GitHub identity and repository access."""
    try:
        status = reviewer_status(_target(target), reviewer)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"Reviewer: {status.reviewer.login}")
    typer.echo(f"Authenticated as: {status.authenticated_login}")
    typer.echo(f"Repository permission: {status.repository_permission}")


@github_app.command("review")
def github_review(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    reviewer: Annotated[str, typer.Option("--reviewer", help="Configured reviewer login.")],
    head: Annotated[str, typer.Option("--head", help="Exact pull-request head commit OID.")],
    report: Annotated[Path, typer.Option("--report", help="Markdown review report file.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Publish a non-approving review report through the configured reviewer identity."""
    try:
        submission = submit_review(_target(target), pr_number, reviewer, head, report)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(
        f"Submitted {submission.state} review for PR #{submission.pr_number} "
        f"as {submission.reviewer} on {submission.head_oid}."
    )


@github_app.command("approve")
def github_approve(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    reviewer: Annotated[str, typer.Option("--reviewer", help="Configured reviewer login.")],
    head: Annotated[str, typer.Option("--head", help="Exact pull-request head commit OID.")],
    report: Annotated[Path, typer.Option("--report", help="Markdown approval report file.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Submit and confirm an independent approval for the exact pull-request head."""
    try:
        submission = approve_pull_request(_target(target), pr_number, reviewer, head, report)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(
        f"Submitted {submission.state} review for PR #{submission.pr_number} "
        f"as {submission.reviewer} on {submission.head_oid}."
    )


@github_app.command("gate")
def github_gate(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Fail unless an opted-in PR currently meets every dev-loop merge gate."""
    try:
        gate = merge_gate(_target(target), pr_number)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"PR #{gate.pr_number} is eligible for dev-loop merge.")
    typer.echo(f"URL: {gate.url}")
    typer.echo(f"Base branch: {gate.policy.base_branch}")
    typer.echo(f"Merge method: {gate.policy.merge_method}")
    if gate.provider_capabilities is not None:
        methods = ", ".join(sorted(gate.provider_capabilities.merge_methods))
        typer.echo(f"Provider allowed merge methods: {methods}")
    typer.echo(f"GitHub checks: {gate.reported_checks} reported, all passing")
    typer.echo(f"GitHub review threads: {gate.resolved_threads} resolved, 0 unresolved")
    typer.echo(
        "Configured reviewer approvals: "
        + (", ".join(gate.approved_reviewers) if gate.approved_reviewers else "none")
    )


@github_app.command("merge-policy")
def github_merge_policy(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Show the configured merge policy and live GitHub compatibility evidence."""
    project = _target(target)
    try:
        provider = _github_provider(project)
        policy = provider.merges.merge_policy(project)
        capabilities = provider.merges.merge_capabilities(project)
    except LibraryError as error:
        _operational_error(str(error))
    compatible = policy.merge_method in capabilities.methods
    typer.echo(f"Provider: source_control:{provider.key.name}")
    typer.echo(f"Base branch: {policy.base_branch}")
    typer.echo(f"Configured method: {policy.merge_method}")
    typer.echo(
        "Provider allowed methods: "
        + (", ".join(sorted(capabilities.methods)) if capabilities.methods else "none")
    )
    typer.echo(f"Provider default method: {capabilities.default_method or 'unknown'}")
    typer.echo("Provider default base branch: " + (capabilities.default_base_branch or "unknown"))
    typer.echo(f"Compatibility: {'PASS' if compatible else 'BLOCKED'}")
    if not compatible:
        raise typer.Exit(1)


@github_app.command("merge")
def github_merge(
    pr_number: Annotated[int, typer.Argument(min=1, help="Open pull request number.")],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="GitHub repository directory.", file_okay=False, dir_okay=True
        ),
    ] = None,
) -> None:
    """Recheck the live gate, then make one guarded merge request for the checked PR head."""
    try:
        gate, merged = merge_pull_request(_target(target), pr_number)
    except LibraryError as error:
        _operational_error(str(error))
    if merged:
        typer.echo(f"Merged PR #{gate.pr_number} into {gate.policy.base_branch}: {gate.url}")
    else:
        typer.echo(
            f"GitHub accepted the merge request for PR #{gate.pr_number}, but it is not merged yet. "
            "A repository merge queue may still be processing it."
        )


@app.command("list")
def list_agents(
    host: Annotated[
        str,
        typer.Option(
            "--host",
            help="Host: codex, antigravity, claude, gemini, or cursor.",
            autocompletion=host_completions,
        ),
    ] = "codex",
) -> None:
    """List bundled agents and whether their selected host skill is current."""
    try:
        home = default_host_home(host)
    except LibraryError as error:
        _operational_error(str(error))
    current_ids = installed_capability_ids(home, host=host)
    typer.echo(f"{'ID':<22} {'NAME':<26} {'TIER':<10} INSTALLED")
    for agent in load_library("agents"):
        current = agent.id in current_ids
        typer.echo(
            f"{agent.id:<22} {agent.name:<26} {agent.model_tier:<10} {'yes' if current else 'no'}"
        )


@resources_app.command("check")
def resources_check(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target", help="Project directory to inspect.", file_okay=False, dir_okay=True
        ),
    ] = None,
    min_free_gb: Annotated[
        float,
        typer.Option("--min-free-gb", min=0.0, help="Minimum required free disk space in GB."),
    ] = DEFAULT_MIN_FREE_GB,
    max_product_gb: Annotated[
        float,
        typer.Option("--max-product-gb", min=0.0, help="Maximum local build/temp footprint in GB."),
    ] = DEFAULT_MAX_PRODUCT_GB,
    max_worktrees: Annotated[
        int,
        typer.Option("--max-worktrees", min=1, help="Maximum allowed active Git worktrees."),
    ] = DEFAULT_MAX_WORKTREES,
) -> None:
    """Check disk headroom, worktree count/placement, and local build footprint read-only."""
    try:
        checks = check_resources(
            _target(target),
            min_free_gb=min_free_gb,
            max_product_gb=max_product_gb,
            max_worktrees=max_worktrees,
        )
    except LibraryError as error:
        _operational_error(str(error))
    for check in checks:
        label = "OK" if check.ok else ("WARN" if check.advisory else "FAIL")
        typer.echo(f"{check.name}: {label} ({check.detail})")
    if not resources_ok(checks):
        raise typer.Exit(1)


@resources_app.command("env")
def resources_env(
    language: Annotated[
        str,
        typer.Option("--language", help="Language profile: rust or python."),
    ] = "rust",
    shell: Annotated[
        str,
        typer.Option("--shell", help="Shell syntax: posix or powershell."),
    ] = "posix",
    shared_root: Annotated[
        Path | None,
        typer.Option("--shared-root", help="Shared cache root directory.", file_okay=False),
    ] = None,
) -> None:
    """Print copy-pasteable environment variables for shared low-footprint build caches."""
    try:
        typer.echo(recommended_env(language, shell=shell, shared_root=shared_root))
    except LibraryError as error:
        _operational_error(str(error))


@resources_app.command("gate-digest")
def resources_gate_digest(
    target: Annotated[
        Path | None,
        typer.Option("--target", help="Git project directory.", file_okay=False, dir_okay=True),
    ] = None,
) -> None:
    """Compute a deterministic fingerprint of the current Git tree and active gate commands."""
    project = _target(target)
    commands: tuple[tuple[str, ...], ...] = ()
    try:
        profile = load_profile(project)
        commands = active_gate_commands(project, profile)
    except LibraryError:
        commands = ()
    try:
        digest, is_clean = gate_digest(project, commands)
    except LibraryError as error:
        _operational_error(str(error))
    typer.echo(f"Digest: {digest}")
    typer.echo(f"Tree:   {'clean' if is_clean else 'dirty'}")


@app.command("domains")
def list_domains() -> None:
    """List Markdown-defined agent domains and their specialist roles."""
    for domain, agents in domains().items():
        typer.echo(f"{domain}: {', '.join(agent.id for agent in agents)}")


@app.command("providers")
def providers() -> None:
    """List registered provider families and implemented capabilities."""
    typer.echo(f"{'PROVIDER':<28} CAPABILITIES")
    for descriptor in default_registry().descriptors():
        capabilities = ", ".join(sorted(capability.value for capability in descriptor.capabilities))
        typer.echo(f"{descriptor.key.qualified_name:<28} {capabilities}")


@app.command("capabilities")
def capabilities() -> None:
    """List what is implemented now and what is only a planned contribution point."""
    typer.echo(f"{'KIND':<12} {'ID':<22} STATUS")
    for kind, identifier, status in capability_rows():
        typer.echo(f"{kind:<12} {identifier:<22} {status}")


@app.command("workflows")
def workflows(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Project whose custom workflows to include.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
) -> None:
    """List bundled workflows and validated project-owned workflows."""
    typer.echo(f"{'ID':<22} {'NAME':<40} DESCRIPTION")
    try:
        available = load_workflows(_target(target))
    except LibraryError as error:
        _operational_error(str(error))
    for workflow in available:
        typer.echo(f"{workflow.id:<22} {workflow.name:<40} {workflow.description}")


def capability_id_completions(incomplete: str) -> list[tuple[str, str]]:
    """Complete bundled workflow and specialist IDs without writes or network calls."""
    normalized = incomplete.casefold()
    items = (*load_library("workflows"), *load_library("agents"))
    return [
        (item.id, item.description) for item in items if item.id.casefold().startswith(normalized)
    ]


@app.command("show")
def show(
    capability_id: Annotated[
        str,
        typer.Argument(
            metavar="CAPABILITY_ID",
            help="Bundled agent, bundled workflow, or project-owned workflow ID.",
            autocompletion=capability_id_completions,
        ),
    ],
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Project whose custom workflows to include.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
) -> None:
    """Show a canonical agent or workflow Markdown contract and its context footprint."""
    project = _target(target)
    is_agent = False
    try:
        item = find_workflow(project, capability_id)
    except LibraryError as workflow_error:
        if "unknown workflow ID" not in str(workflow_error):
            _operational_error(str(workflow_error))
        try:
            item = find_item("agents", capability_id)
            is_agent = True
        except LibraryError as error:
            available = ", ".join(
                [
                    *(wf.id for wf in load_workflows(project)),
                    *(ag.id for ag in load_library("agents")),
                ]
            )
            raise typer.BadParameter(
                f"unknown capability ID {capability_id!r}; available: {available}",
                param_hint="CAPABILITY_ID",
            ) from error
    support = item_support_paths(item)
    if is_agent:
        core_bytes = len(_library_resource(f"agents/{item.relative_path}").read_bytes())
        closure_bytes = _agent_closure_bytes(item)
        fixture = next(f for f in load_evaluation_fixtures() if f.agent_id == item.id)
        meta = (
            f"Specialist · Domain: {agent_domain(item)} · tier: {item.model_tier} · v{item.version}"
            f" · {core_bytes}/{MAX_AGENT_CORE_BYTES} B core"
            f" · {closure_bytes}/{MAX_AGENT_CLOSURE_BYTES} B closure"
            f" · {len(fixture.cases)} eval cases"
        )
    else:
        wf_bytes = len(item.body.encode("utf-8"))
        meta = f"Workflow · v{item.version} · {wf_bytes} B body · {len(support)} support file(s)"
    typer.echo(f"{item.name} ({item.id})\n{item.description}\n{meta}\n")
    if support:
        typer.echo(f"Conditional support: {', '.join(support)}\n")
    typer.echo(item.body, nl=False)


@app.command("validate")
def validate(
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Optional project directory whose .172x/workflows/ files should also be validated.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
) -> None:
    """Deterministically validate the canonical library, byte budgets, and local workflows."""
    project = _target(target)
    try:
        bundled_agents, bundled_workflows = validate_library()
        fixtures = load_evaluation_fixtures()
        project_workflows = load_project_workflows(project)
        load_workflows(project)
        total_bytes = operational_library_bytes()
    except LibraryError as error:
        _operational_error(str(error))
    eval_cases = sum(len(fixture.cases) for fixture in fixtures)
    typer.echo(
        f"Library valid: {len(bundled_agents)} agents · {len(bundled_workflows)} bundled workflows"
        f" · {len(project_workflows)} project workflows · {eval_cases} evaluation cases"
        f" · {total_bytes / 1024:.1f}/{MAX_OPERATIONAL_LIBRARY_BYTES / 1024:.0f} KB budget"
    )


@app.command("doctor")
def doctor(
    host: Annotated[
        str | None,
        typer.Option(
            "--host",
            help="Host; defaults to activation host or codex.",
            autocompletion=host_completions,
        ),
    ] = None,
    target: Annotated[
        Path | None,
        typer.Option(
            "--target",
            help="Project to diagnose.",
            file_okay=False,
            dir_okay=True,
        ),
    ] = None,
) -> None:
    """Perform read-only global-installation, activation, and executable checks."""
    project = _target(target)
    try:
        validate_library()
        project_ok = project.expanduser().resolve().is_dir()
    except LibraryError as error:
        _operational_error(str(error))
    profile: ProjectProfile | None = None
    profile_error: str | None = None
    if project_ok:
        try:
            profile = load_profile(project)
        except LibraryError as error:
            profile_error = str(error)
    host = host or (profile.host if profile is not None else "codex")
    try:
        name = host_name(host)
        home = default_host_home(host)
    except LibraryError as error:
        _operational_error(str(error))
    if profile is not None:
        profile = replace(profile, host=host)
    installed_capabilities = installed_capability_ids(home, host=host) if home.is_dir() else ()
    skill_ok = bool(installed_capabilities)
    active = active_workflow(project) if project_ok else None
    active_path = project.expanduser().resolve() / ".172x/active-workflow" if project_ok else None
    active_ok = active is not None or active_path is None or not active_path.exists()
    if active is not None:
        active_ok = workflow_integration_current(home, active, host=host)
    typer.echo("Library:          OK")
    typer.echo(f"Target:           {'OK' if project_ok else 'FAIL'}")
    if skill_ok:
        total = len(load_library("agents")) + len(load_library("workflows"))
        scope = "complete" if len(installed_capabilities) == total else "focused"
        typer.echo(f"Global Forge:     OK ({scope} {len(installed_capabilities)}/{total}; {home})")
    else:
        typer.echo(f"Global Forge:     MISSING OR OUTDATED ({home})")
    typer.echo(f"Active workflow:  {active if active is not None else 'NONE OR INVALID'}")
    if active is not None and not active_ok:
        typer.echo(
            f"Workflow skill:   MISSING OR OUTDATED; run: agents install {host} --only {active}"
        )
    executable_ok = shutil.which(host_executable(host)) is not None
    typer.echo(f"{name} executable: {'OK' if executable_ok else 'NOT FOUND'}")
    prerequisite_ok = True
    if profile is not None:
        typer.echo(
            f"Activation:       OK ({profile.language}; gates: {', '.join(profile.gate_tools)})"
        )
        rows = prerequisite_rows(project, profile)
        for label, ok, detail in rows:
            state = "OK" if ok else "FAIL" if not label.endswith("reviewer identity") else "CHECK"
            typer.echo(f"{label}: {state} ({detail})")
        prerequisite_ok = prerequisites_ok(rows)
    elif profile_error is not None:
        typer.echo(f"Activation:       NONE OR INVALID ({profile_error})")
    if (
        not project_ok
        or not skill_ok
        or not active_ok
        or not executable_ok
        or not prerequisite_ok
        or profile_error is not None
    ):
        raise typer.Exit(1)


def create_app() -> typer.Typer:
    """Return the product command group for the public 172X plugin contract."""
    return app


def main() -> None:
    """Run 172X Agents as a standalone command."""
    app()
