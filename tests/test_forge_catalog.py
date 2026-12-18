import importlib.util
import re
from pathlib import Path

from agent_workflows.library import load_library


def _catalog_module():
    source = Path(__file__).parents[1] / "scripts" / "generate_forge_catalog.py"
    spec = importlib.util.spec_from_file_location("forge_catalog", source)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _canonical_flow_steps(body: str) -> list[str]:
    match = re.search(r"^## Flow\s*$([\s\S]*?)(?=^## |\Z)", body, re.MULTILINE)
    assert match is not None
    return [
        " ".join(item.split())
        for item in re.findall(r"^\d+\.\s+([\s\S]*?)(?=^\d+\.\s+|\Z)", match.group(1), re.MULTILINE)
    ]


def test_forge_catalog_is_derived_from_every_canonical_agent_and_workflow() -> None:
    catalog = _catalog_module().build_catalog()

    assert {agent["slug"] for agent in catalog["agents"]} == {
        agent.id for agent in load_library("agents")
    }
    assert {workflow["slug"] for workflow in catalog["workflows"]} == {
        workflow.id for workflow in load_library("workflows")
    }
    dev_loop = next(workflow for workflow in catalog["workflows"] if workflow["slug"] == "dev-loop")
    assert dev_loop["agents"] == [
        "brief-author",
        "principal-engineer",
        "qa-engineer",
        "pr-reviewer",
    ]
    for agent in catalog["agents"]:
        assert agent["useWhen"]
        assert agent["doNotUseWhen"]
        assert agent["reviewed"] is True
        assert agent["reviewedBasis"] == "editorial-canonical-contract"
        assert agent["badges"] == ["172X Reviewed", "Evidence required"]
        assert isinstance(agent["coreWords"], int) and agent["coreWords"] > 100
        assert isinstance(agent["supportFiles"], list)
        assert agent["evalCases"] == 6
        assert "**Use this agent when:**" not in agent["useWhen"]
        assert "**Do not use this agent when:**" not in agent["useWhen"]
        assert "**Do not use this agent when:**" not in agent["doNotUseWhen"]

    designer = next(agent for agent in catalog["agents"] if agent["slug"] == "ux-ui-designer")
    assert (
        "identified authoritative brief or specification with explicit pre-build"
        in designer["useWhen"]
    )
    assert "new brand/visual identity" in designer["doNotUseWhen"]
    assert designer["version"] == "5"
    operational = next(
        agent for agent in catalog["agents"] if agent["slug"] == "operational-readiness-reviewer"
    )
    assert operational["version"] == "11"


def test_shared_agent_card_explains_the_reviewed_basis_on_every_card_route() -> None:
    root = Path(__file__).parents[1] / "forge" / "src"
    card = (root / "components" / "AgentCard.tsx").read_text(encoding="utf-8")

    assert "Record<Agent['reviewedBasis'], string>" in card
    assert "'editorial-canonical-contract'" in card
    assert "Editorial review against the canonical role contract" in card
    assert "not a claim of repeated-host behavioral validation" in card
    assert "reviewedBasisCopy[agent.reviewedBasis]" in card
    for route in ("AgentsIndex.tsx", "Home.tsx", "AgentCategory.tsx"):
        source = (root / "pages" / route).read_text(encoding="utf-8")
        assert "<AgentCard" in source, route


def test_markdown_list_projection_joins_wrapped_items_without_changing_boundaries() -> None:
    catalog_module = _catalog_module()

    assert catalog_module.lines(
        "1. First ordered item starts\n"
        "and continues lazily without indentation.\n"
        "   and continues on its owning line.\n"
        "2. Second ordered item remains separate.\n\n"
        "Later prose must not become part of the second item.\n"
    ) == [
        (
            "First ordered item starts and continues lazily without indentation. "
            "and continues on its owning line."
        ),
        "Second ordered item remains separate.",
    ]
    assert catalog_module.lines(
        "- First bullet starts\nwith a lazy continuation.\n- Second bullet stays separate.\n"
    ) == [
        "First bullet starts with a lazy continuation.",
        "Second bullet stays separate.",
    ]


def test_forge_workflow_steps_preserve_conditional_transitions_and_complete_sentences() -> None:
    workflows = {
        workflow["slug"]: workflow for workflow in _catalog_module().build_catalog()["workflows"]
    }
    canonical = {
        workflow.id: _canonical_flow_steps(workflow.body) for workflow in load_library("workflows")
    }
    idea_to_build = workflows["idea-to-build"]["steps"]
    idea_to_product = workflows["idea-to-product"]["steps"]

    assert {slug: workflow["steps"] for slug, workflow in workflows.items()} == canonical
    assert {slug: len(workflow["steps"]) for slug, workflow in workflows.items()} == {
        "dev": 5,
        "dev-loop": 10,
        "idea-to-build": 10,
        "idea-to-product": 12,
    }
    assert all(
        step.endswith((".", "!", "?"))
        for workflow in workflows.values()
        for step in workflow["steps"]
    )
    assert workflows["dev-loop"]["steps"][0] == (
        "Read the matching local `.172x/contexts.toml` activation entry and local Git metadata "
        "reviewer configuration, then validate the active language, expected gate tools, and "
        "configured reviewer credentials before any work. `brief-author` converts the task and "
        "supplied context into one identified focused brief with source/evidence state, acceptance "
        "criteria, non-goals, assumptions, unresolved decisions, risks, and the active engineering "
        "gate. Before workspace normalization, confirm that the brief fits this bounded workflow. "
        "If it requires discovery, UX/architecture reconciliation, threat modeling, infrastructure "
        "selection, separate frontend/backend/security review, or operational readiness, stop and "
        "route it to `idea-to-build` or `idea-to-product`; do not add an ad hoc specialist branch "
        "to `dev-loop`."
    )

    assert len(idea_to_build) == 10
    assert len(idea_to_product) == 12
    for steps in (idea_to_build, idea_to_product):
        assert any(
            "`principal-infrastructure-architect` only when infrastructure selection, environment, "
            "operating model, or workload-derived cost is material." in step
            for step in steps
        )
        assert any(
            "Activate `threat-modeling-specialist` only when" in step
            and "availability risk." in step
            for step in steps
        )
        assert any(
            "activate `operational-readiness-reviewer` only when deployment, migration, persistent "
            "state, observability, capacity/quota, dependency, recovery, runbook, or support "
            "concerns are material." in step
            for step in steps
        )
