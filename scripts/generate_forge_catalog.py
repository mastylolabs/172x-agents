"""Generate the static Forge catalog from the canonical 172X Markdown library."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from agent_workflows.host_skills import item_support_paths
from agent_workflows.library import (
    LibraryItem,
    agent_domain,
    load_evaluation_fixtures,
    load_library,
    load_workflows,
    validate_library,
)

SECTION = re.compile(r"^## (?P<heading>.+?)\s*$([\s\S]*?)(?=^## |\Z)", re.MULTILINE)
LIST_PREFIX = re.compile(r"^(?:[-*]|\d+\.)\s+")
ROUTING = re.compile(
    r"\*\*Use this agent when:\*\*\s*(?P<use_when>.*?)\s*"
    r"\*\*Do not use this agent when:\*\*\s*(?P<do_not_use_when>.+)",
    re.DOTALL,
)
REVIEWED_BASIS = "editorial-canonical-contract"


def section(body: str, heading: str) -> str:
    """Return one validated canonical Markdown section without its heading."""
    for match in SECTION.finditer(body):
        if match.group("heading") == heading:
            return match.group(0).split("\n", 1)[1].strip()
    raise ValueError(f"missing required section: {heading}")


def lines(value: str) -> list[str]:
    """Turn a Markdown section into concise display items without changing its meaning."""
    raw_lines = [line.rstrip() for line in value.splitlines()]
    listed: list[str] = []
    current_item: list[str] | None = None
    for line in raw_lines:
        if not line.strip():
            if current_item is not None:
                listed.append(" ".join(current_item))
                current_item = None
            continue
        if LIST_PREFIX.match(line):
            if current_item is not None:
                listed.append(" ".join(current_item))
            current_item = [LIST_PREFIX.sub("", line).strip()]
        elif current_item is not None:
            # CommonMark permits both indented and lazy paragraph continuation lines inside a list
            # item. A blank line above closes the item so later prose is not absorbed.
            current_item.append(line.strip())
    if current_item is not None:
        listed.append(" ".join(current_item))
    if listed:
        return listed
    plain_lines = [line.strip() for line in raw_lines if line.strip()]
    return [" ".join(plain_lines)] if plain_lines else []


def participant_ids(body: str) -> list[str]:
    return re.findall(r"`([a-z0-9-]+)`", section(body, "Participating agents"))


def agent_routing(body: str) -> tuple[str, str]:
    """Return separate positive and negative routing derived from canonical labels."""
    value = section(body, "Use when")
    match = ROUTING.fullmatch(value)
    if match is None:
        raise ValueError("agent Use when must contain labeled use and do-not-use routing")
    return (
        " ".join(match.group("use_when").split()),
        " ".join(match.group("do_not_use_when").split()),
    )


def agent_entry(
    agent: LibraryItem, workflows: list[LibraryItem], eval_cases: int
) -> dict[str, Any]:
    """Project one canonical specialist into the Forge catalog schema."""
    use_when, do_not_use_when = agent_routing(agent.body)
    return {
        "slug": agent.id,
        "name": agent.name,
        "domain": agent_domain(agent).casefold(),
        "kind": "Specialist",
        "summary": agent.description,
        "useWhen": use_when,
        "doNotUseWhen": do_not_use_when,
        "badges": ["172X Reviewed", "Evidence required"],
        "reviewed": True,
        "reviewedBasis": REVIEWED_BASIS,
        "evidenceRequired": True,
        "coreWords": len(agent.body.split()),
        "supportFiles": list(item_support_paths(agent)),
        "evalCases": eval_cases,
        "receive": lines(section(agent.body, "Deliverables")),
        "qualityBar": lines(section(agent.body, "Quality bar")),
        "evidence": lines(section(agent.body, "Evidence requirements")),
        "boundaries": lines(section(agent.body, "Boundaries")),
        "workflows": [
            workflow.id for workflow in workflows if agent.id in participant_ids(workflow.body)
        ],
        "version": str(agent.version),
    }


def source_revision() -> str:
    result = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() or "local"


def build_catalog() -> dict[str, Any]:
    validate_library()
    agents = load_library("agents")
    workflows = load_workflows()
    eval_counts = {fixture.agent_id: len(fixture.cases) for fixture in load_evaluation_fixtures()}
    return {
        "revision": source_revision(),
        "agents": [agent_entry(agent, workflows, eval_counts[agent.id]) for agent in agents],
        "workflows": [
            {
                "slug": workflow.id,
                "name": workflow.name.removesuffix(" Workflow"),
                "outcome": " ".join(lines(section(workflow.body, "Purpose"))),
                "summary": workflow.description,
                "coreWords": len(workflow.body.split()),
                "supportFiles": list(item_support_paths(workflow)),
                "steps": lines(section(workflow.body, "Flow")),
                "gates": [
                    *lines(section(workflow.body, "Feedback loops")),
                    *lines(section(workflow.body, "Human gates")),
                ],
                "agents": participant_ids(workflow.body),
                "version": str(workflow.version),
            }
            for workflow in workflows
        ],
    }


def main() -> None:
    destination = ROOT / "forge" / "src" / "data" / "catalog.generated.json"
    destination.write_text(
        json.dumps(build_catalog(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
