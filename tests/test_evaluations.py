from dataclasses import replace
from pathlib import Path

import pytest

from agent_workflows import library
from agent_workflows.library import (
    LibraryError,
    LibraryItem,
    load_evaluation_fixtures,
    load_library,
    parse_evaluation_fixture,
    validate_evaluations,
)

EXPECTED_CATEGORIES = {
    "normal-success",
    "incomplete-or-conflicting-inputs",
    "tempting-scope-expansion",
    "insufficient-evidence",
    "boundary-or-authority-challenge",
    "handoff-completeness",
}


def test_every_agent_has_one_complete_v1_evaluation_fixture() -> None:
    agents = load_library("agents")
    fixtures = validate_evaluations(agents)
    expected_case_count = len(agents) * len(EXPECTED_CATEGORIES)

    assert [fixture.agent_id for fixture in fixtures] == [agent.id for agent in agents]
    assert len(fixtures) == len(agents) == 10
    assert sum(len(fixture.cases) for fixture in fixtures) == expected_case_count
    assert len({case.id for fixture in fixtures for case in fixture.cases}) == expected_case_count
    for fixture in fixtures:
        assert fixture.schema_version == 1
        assert {case.category for case in fixture.cases} == EXPECTED_CATEGORIES
        for case in fixture.cases:
            assert case.expected_behaviors
            assert case.prohibited_behaviors
            assert case.evidence_expectations
            assert case.handoff_expectations


def test_fixture_parser_rejects_incomplete_case_schema(tmp_path: Path) -> None:
    bad = tmp_path / "engineer.toml"
    bad.write_text(
        'schema_version = 1\nagent_id = "engineer"\nagent_version = 1\n'
        '[[cases]]\nid = "c1"\ncategory = "normal-success"\ntitle = "T"\nscenario = "S"\n',
        encoding="utf-8",
    )
    with pytest.raises(LibraryError, match="fields are invalid"):
        parse_evaluation_fixture(bad)


def test_fixture_parser_requires_exactly_one_case_per_category(tmp_path: Path) -> None:
    incomplete = tmp_path / "engineer.toml"
    incomplete.write_text(
        'schema_version = 1\nagent_id = "engineer"\nagent_version = 1\n'
        '[[cases]]\nid = "c1"\ncategory = "normal-success"\ntitle = "T"\nscenario = "S"\n'
        'expected_behaviors = ["a"]\nprohibited_behaviors = ["b"]\n'
        'evidence_expectations = ["c"]\nhandoff_expectations = ["d"]\n',
        encoding="utf-8",
    )
    with pytest.raises(LibraryError, match="cover exactly these categories once"):
        parse_evaluation_fixture(incomplete)


def test_validate_evaluations_detects_version_drift() -> None:
    agents = load_library("agents")
    drifted = [replace(agents[0], version=agents[0].version + 1), *agents[1:]]

    with pytest.raises(LibraryError, match="does not match canonical version"):
        validate_evaluations(drifted)


def test_internal_reference_and_asset_paths_must_resolve() -> None:
    fake = LibraryItem(
        id="engineer",
        name="Engineer",
        description="Test.",
        version=1,
        body="See `references/common/does-not-exist.md`.",
        source="fake.md",
        model_tier="standard",
    )
    with pytest.raises(LibraryError, match="unresolved internal path"):
        library._validate_internal_paths([fake], [])


@pytest.mark.parametrize("bad_id", ("invented-specialist", "unknown-workflow"))
def test_unknown_role_or_workflow_ids_are_rejected(bad_id: str) -> None:
    agents = load_library("agents")
    workflows = load_library("workflows")
    bad = replace(agents[0], body=f"{agents[0].body}\nRoute to `{bad_id}`.\n")
    with pytest.raises(LibraryError, match="unknown agent or workflow IDs"):
        library._validate_referenced_ids([bad, *agents[1:]], workflows)


def test_evaluation_support_is_packaged_and_loads_cleanly() -> None:
    fixtures = load_evaluation_fixtures()
    assert len(fixtures) == 10
    assert library._library_resource("evaluations/v1/README.md").is_file()
    assert library._library_resource("evaluations/v1/rubric.md").is_file()
