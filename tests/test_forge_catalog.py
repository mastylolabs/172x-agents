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
    assert dev_loop["agents"] == ["brief-planner", "engineer", "verifier"]
    for agent in catalog["agents"]:
        assert agent["useWhen"]
        assert agent["doNotUseWhen"]
        assert agent["modelTier"] in {"fast", "standard", "deep"}
        assert agent["reviewed"] is True
        assert agent["reviewedBasis"] == "editorial-canonical-contract"
        assert "172X Reviewed" in agent["badges"]
        assert 0 < agent["coreBytes"] <= 2_560
        assert 0 < agent["closureBytes"] <= 12_288
        assert isinstance(agent["supportFiles"], list)
        assert agent["evalCases"] == 6
        assert "**Use this agent when:**" not in agent["useWhen"]
        assert "**Do not use this agent when:**" not in agent["doNotUseWhen"]


def test_shared_agent_card_explains_the_reviewed_basis_on_every_card_route() -> None:
    root = Path(__file__).parents[1] / "forge" / "src"
    card = (root / "components" / "AgentCard.tsx").read_text(encoding="utf-8")

    assert "Record<Agent['reviewedBasis'], string>" in card
    assert "'editorial-canonical-contract'" in card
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


def test_forge_workflow_steps_match_canonical_workflows() -> None:
    workflows = {
        workflow["slug"]: workflow for workflow in _catalog_module().build_catalog()["workflows"]
    }
    canonical = {
        workflow.id: _canonical_flow_steps(workflow.body) for workflow in load_library("workflows")
    }
    assert {slug: workflow["steps"] for slug, workflow in workflows.items()} == canonical
    assert set(workflows) == {"fast", "dev", "dev-loop", "product"}
