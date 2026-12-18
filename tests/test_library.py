from pathlib import Path

import pytest

from agent_workflows.library import (
    MAX_AGENT_CLOSURE_BYTES,
    MAX_AGENT_CORE_BYTES,
    MAX_OPERATIONAL_LIBRARY_BYTES,
    LibraryError,
    _agent_closure_bytes,
    _library_resource,
    domains,
    find_item,
    load_workflows,
    operational_library_bytes,
    parse_markdown,
    validate_library,
)


def test_bundled_library_validates_and_enforces_lean_budgets() -> None:
    agents, workflows = validate_library()

    assert [agent.id for agent in agents] == sorted(agent.id for agent in agents)
    assert len(agents) == 10
    assert {workflow.id for workflow in workflows} == {"fast", "dev", "dev-loop", "product"}
    assert operational_library_bytes() <= MAX_OPERATIONAL_LIBRARY_BYTES

    for agent in agents:
        assert agent.model_tier in {"fast", "standard", "deep"}
        core_bytes = len(_library_resource(f"agents/{agent.relative_path}").read_bytes())
        assert core_bytes <= MAX_AGENT_CORE_BYTES
        assert _agent_closure_bytes(agent) <= MAX_AGENT_CLOSURE_BYTES


def test_domains_cover_every_canonical_role_once() -> None:
    grouped = domains()

    assert list(grouped) == ["Product", "Design", "Platform", "Quality", "Security"]
    assert [agent.id for agent in grouped["Product"]] == ["brief-planner"]
    assert [agent.id for agent in grouped["Design"]] == ["product-designer"]
    assert [agent.id for agent in grouped["Platform"]] == [
        "database-migration-specialist",
        "engineer",
        "system-architect",
    ]
    assert [agent.id for agent in grouped["Quality"]] == [
        "codebase-auditor",
        "operations-reviewer",
        "root-cause-debugger",
        "verifier",
    ]
    assert [agent.id for agent in grouped["Security"]] == ["security-specialist"]


def test_model_tier_distribution_routes_mechanical_and_deep_roles_distinctly() -> None:
    agents = {agent.id: agent for agent in validate_library()[0]}

    assert agents["brief-planner"].model_tier == "fast"
    assert agents["engineer"].model_tier == "standard"
    assert agents["product-designer"].model_tier == "standard"
    assert agents["verifier"].model_tier == "standard"
    assert agents["operations-reviewer"].model_tier == "standard"
    assert agents["root-cause-debugger"].model_tier == "standard"
    assert agents["system-architect"].model_tier == "deep"
    assert agents["security-specialist"].model_tier == "deep"
    assert agents["codebase-auditor"].model_tier == "deep"
    assert agents["database-migration-specialist"].model_tier == "deep"


def test_workflows_enforce_risk_tiering_resource_policy_and_owner_acceptance() -> None:
    fast = find_item("workflows", "fast")
    dev = find_item("workflows", "dev")
    dev_loop = find_item("workflows", "dev-loop")
    product = find_item("workflows", "product")

    assert "`engineer`" in fast.body and "`verifier`" in fast.body
    assert "agents resources gate-digest" in fast.body
    assert "agents resources check" in dev.body
    assert "owner usability walkthrough" in dev.body
    assert "agents github gate" in dev_loop.body
    assert "agents github merge" in dev_loop.body
    assert "Owner Design Gate" in product.body
    assert "Owner Build Gate" in product.body
    assert "Owner Usability Checkpoint" in product.body


def test_coordinator_skill_is_lean_and_free_of_legacy_contradictions() -> None:
    skill = _library_resource("codex/SKILL.md").read_text(encoding="utf-8")

    assert "name: 172x" in skill
    assert "172X custom agent" not in skill
    assert "model_tier" in skill
    assert "agents resources check" in skill
    assert "agents resources gate-digest" in skill
    assert len(skill.encode("utf-8")) <= 3_500


def test_product_designer_prioritizes_visual_craft_and_owner_walkthrough() -> None:
    designer = find_item("agents", "product-designer")

    assert "references/design/product-craft.md" in designer.body
    assert "visual hierarchy" in designer.body
    assert "owner usability walkthrough" in designer.body


def test_parse_markdown_rejects_malformed_frontmatter_and_invalid_model_tier(
    tmp_path: Path,
) -> None:
    bad_tier = tmp_path / "agent.md"
    bad_tier.write_text(
        "---\nid: bad\nname: Bad\ndescription: Bad.\nversion: 1\nmodel_tier: ultra\n---\n",
        encoding="utf-8",
    )
    with pytest.raises(LibraryError, match="model_tier"):
        parse_markdown(bad_tier, kind="agents")

    missing_tier = tmp_path / "missing-tier.md"
    missing_tier.write_text(
        "---\nid: bad\nname: Bad\ndescription: Bad.\nversion: 1\n---\n",
        encoding="utf-8",
    )
    with pytest.raises(LibraryError, match="missing model_tier"):
        parse_markdown(missing_tier, kind="agents")

    no_fence = tmp_path / "no-fence.md"
    no_fence.write_text("# No frontmatter\n", encoding="utf-8")
    with pytest.raises(LibraryError, match="must begin with ---"):
        parse_markdown(no_fence)


def test_project_workflows_load_and_validate_against_canonical_agents(tmp_path: Path) -> None:
    wf_dir = tmp_path / ".172x" / "workflows"
    wf_dir.mkdir(parents=True)
    (wf_dir / "custom-slice.md").write_text(
        "---\n"
        "id: custom-slice\n"
        "name: Custom Slice Workflow\n"
        "description: Project-specific bounded slice.\n"
        "version: 1\n"
        "---\n"
        "## Purpose\nRun custom slice.\n"
        "## Inputs\nBrief.\n"
        "## Participating agents\n- `engineer`\n- `verifier`\n"
        "## Flow\n1. `engineer` builds.\n2. `verifier` verifies.\n"
        "## Parallel work\nSequential.\n"
        "## Feedback loops\nMax 2 cycles.\n"
        "## Human gates\nHuman approves merge.\n"
        "## Completion criteria\nVerifier returns APPROVED.\n"
        "## Failure and escalation\nStop on failure.\n",
        encoding="utf-8",
    )

    loaded = load_workflows(tmp_path)
    assert "custom-slice" in {wf.id for wf in loaded}
