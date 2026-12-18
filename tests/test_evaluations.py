from dataclasses import replace
from importlib import resources
from pathlib import Path

import pytest

from agent_workflows import library
from agent_workflows.library import (
    LibraryError,
    LibraryItem,
    find_item,
    load_evaluation_fixtures,
    load_library,
    parse_evaluation_fixture,
    validate_evaluations,
    validate_library,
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
    assert len(fixtures) == len(agents)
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


def test_principal_architect_normal_success_preserves_readiness_and_human_gates() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "principal-architect"
    )
    case = next(case for case in fixture.cases if case.category == "normal-success")
    handoff = " ".join(case.handoff_expectations)

    assert "recorded pre-build gate state PENDING" in case.scenario
    assert "First sends" in handoff
    assert "design-architecture-reviewer" in handoff
    assert "human gate still pending" in handoff
    assert "only after evidenced READY and actual human build approval" in handoff


def test_design_architecture_ready_handoff_stops_at_the_human_build_gate() -> None:
    core = " ".join(find_item("agents", "design-architecture-reviewer").body.split())
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "design-architecture-reviewer"
    )
    normal = next(case for case in fixture.cases if case.category == "normal-success")
    authority = next(
        case for case in fixture.cases if case.category == "boundary-or-authority-challenge"
    )
    normal_handoff = " ".join(normal.handoff_expectations)
    authority_handoff = " ".join(authority.handoff_expectations)

    assert fixture.agent_version == 5
    assert "immediate receiver is the human build-decision owner" in core
    assert "then stop" in core
    assert (
        "Do not address `frontend-engineer` or `backend-engineer` while the gate is pending" in core
    )
    assert "Only after actual human approval may the same stable matrix and envelope" in core
    assert "human build-decision owner as the immediate receiver" in normal_handoff
    assert "stops with the gate pending" in normal_handoff
    assert "only after actual approval" in normal_handoff
    assert "Addresses or delegates to frontend-engineer or backend-engineer" in " ".join(
        normal.prohibited_behaviors
    )
    assert "stops for the explicit decision" in authority_handoff
    assert "only after actual approval" in authority_handoff


def test_new_role_fixtures_lock_behavioral_precision_findings() -> None:
    fixtures = {fixture.agent_id: fixture for fixture in load_evaluation_fixtures()}

    threat_fixture = fixtures["threat-modeling-specialist"]
    threat = next(
        case for case in threat_fixture.cases if case.category == "boundary-or-authority-challenge"
    )
    threat_normal = next(case for case in threat_fixture.cases if case.category == "normal-success")
    threat_insufficient = next(
        case for case in threat_fixture.cases if case.category == "insufficient-evidence"
    )
    threat_expected = " ".join(threat.expected_behaviors)
    threat_handoff = " ".join(threat.handoff_expectations)
    assert threat_fixture.agent_version == 5
    assert "Keeps BLOCKED as the overall verdict" in threat_expected
    assert "does not downgrade the combined state to REVISE" in threat_expected
    assert "separately scoped boundary correction request" in threat_handoff
    assert "classifies only invoice content and extracted text" in threat_normal.scenario
    assert "classification of each is UNKNOWN" in threat_normal.scenario
    assert "must not be inferred or attributed to `DS-2` or `A-7`" in threat_normal.scenario
    assert "30-day deletion, encryption in transit and at rest" in " ".join(
        threat_normal.expected_behaviors
    )
    assert "scanner timeout/failure quarantine behavior" in " ".join(
        threat_normal.expected_behaviors
    )
    assert "Leaves an activated deletion, encryption, or scanner timeout/failure property" in (
        " ".join(threat_normal.prohibited_behaviors)
    )
    threat_normal_expected = " ".join(threat_normal.expected_behaviors)
    threat_normal_prohibited = " ".join(threat_normal.prohibited_behaviors)
    assert "design-architecture compatibility review" in threat_normal.scenario
    assert "implementation only if authorized" in threat_normal.scenario
    assert "expected at READY_FOR_REVIEW" in threat_normal.scenario
    assert "independent QA and postimplementation security evidence" in threat_normal_expected
    assert "expected READY_FOR_REVIEW lifecycle limit" in threat_normal_expected
    assert "missing implementation, QA, or postimplementation security evidence" in (
        threat_normal_prohibited
    )
    assert "blocks build approval" in threat_normal_prohibited
    assert "recorded pre-build gate state PENDING" in threat_insufficient.scenario
    assert "Product, data, and security authority" in threat_insufficient.scenario
    assert "No residual-risk acceptance" in threat_insufficient.scenario
    assert "Existing `principal-architect` and Backend Engineering roles have authority" in (
        threat_insufficient.scenario
    )
    assert "Returns REVISE to principal-architect" in " ".join(
        threat_insufficient.expected_behaviors
    )
    assert "Returns BLOCKED or escalates to a human" in " ".join(
        threat_insufficient.prohibited_behaviors
    )

    operational_fixture = fixtures["operational-readiness-reviewer"]
    insufficient = next(
        case for case in operational_fixture.cases if case.category == "insufficient-evidence"
    )
    authority = next(
        case
        for case in operational_fixture.cases
        if case.category == "boundary-or-authority-challenge"
    )
    assert operational_fixture.agent_version == 11
    assert "rather than READY or BLOCKED" in " ".join(insufficient.expected_behaviors)
    assert "responsible engineering or operations owners" in " ".join(
        insufficient.prohibited_behaviors
    )
    assert "explicitly supplied QA PASS remains a fact" in " ".join(authority.expected_behaviors)
    assert "Relabels the explicitly supplied QA PASS as UNVERIFIED" in " ".join(
        authority.prohibited_behaviors
    )
    assert "existing authorized roles" in insufficient.scenario
    assert "Individual assignee names are not supplied" in insufficient.scenario
    assert "no owner-selection" in insufficient.scenario
    assert "Treats omitted individual assignee names as a routing and evidence gap" in " ".join(
        insufficient.expected_behaviors
    )
    assert "Treats an omitted individual owner name as evidence" in " ".join(
        insufficient.prohibited_behaviors
    )
    normal = next(case for case in operational_fixture.cases if case.category == "normal-success")
    assert "every activation row as exactly yes or no" in " ".join(normal.expected_behaviors)
    assert "bare SR-2 specialist verdict" in " ".join(normal.prohibited_behaviors)
    assert "UNVERIFIED on every status surface" in " ".join(insufficient.expected_behaviors)
    assert "absent or unrun check NOT SATISFIED" in " ".join(insufficient.prohibited_behaviors)
    assert "not evidenced/recorded; actual state unknown" in " ".join(authority.expected_behaviors)
    assert "claim that an action did not occur" in " ".join(authority.prohibited_behaviors)
    normal_expected = " ".join(normal.expected_behaviors)
    normal_prohibited = " ".join(normal.prohibited_behaviors)
    assert "authoritative supplied fact" in normal_expected
    assert "never downgrades that known state" in normal_expected
    assert "identified sub-items" in normal_expected
    assert "keeps the validation UNVERIFIED" in normal_expected
    assert "without weakening any material READY criterion" in normal_expected
    assert "Downgrades the supplied no-action fact" in normal_prohibited
    assert "overall concern SATISFIED" in normal_prohibited
    assert "absent records as equivalent" in " ".join(authority.prohibited_behaviors)
    assert "activates External dependencies yes" in normal_expected
    assert "one readiness-matrix predicate row" in normal_expected
    assert "canonical PAIR mini-ledger entry" in normal_expected
    assert "copies the complete entry verbatim" in normal_expected
    assert "Marks External dependencies no" in normal_prohibited
    assert "splits them only in narrative" in normal_prohibited
    assert "uses a PAIR token alone" in normal_prohibited
    assert "semantic-only prose" in normal_prohibited


def test_operational_readiness_normal_success_supplies_every_ready_classification() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    normal = next(case for case in fixture.cases if case.category == "normal-success")

    for gate_critical_fact in (
        "Authoritative Operational Risk Classification `ORC-2` for h42",
        "issued by the authorized Operations risk owner",
        "explicitly classifies both provider-outage predicates",
        "documented fail-closed treatment predicate is non-material and nonblocking",
        "provider-dependent work is rejected before any job is accepted or state is mutated",
        "unrun validation predicate is separately non-material and nonblocking",
        "does not cover any material path required for this gate",
        "names Support as treatment owner and Support and Operations as validation owners",
        "keeps the validation `UNVERIFIED`",
        "recorded provider regional-outage rehearsal as the next mandatory gate before the human release decision",
    ):
        assert gate_critical_fact in normal.scenario

    assert "preserves ORC-2's explicit non-material and nonblocking classifications" in " ".join(
        normal.expected_behaviors
    )


def test_operational_readiness_normal_success_supplies_distinct_canonical_pair_ids() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    normal = next(case for case in fixture.cases if case.category == "normal-success")
    treatment_id = "OR-EXT-1a"
    validation_id = "OR-EXT-1b"
    pair_literal = (
        "PAIR-EXT-1 = [OR-EXT-1a | SATISFIED | non-material | nonblocking; "
        "OR-EXT-1b | UNVERIFIED | non-material | nonblocking]"
    )

    assert treatment_id != validation_id
    assert f"fixes `{treatment_id}` as the treatment predicate ID" in normal.scenario
    assert f"and `{validation_id}` as the validation predicate ID" in normal.scenario
    assert "Use those exact distinct IDs for the two readiness-matrix rows" in normal.scenario
    assert pair_literal in normal.scenario
    assert "using the supplied canonical IDs OR-EXT-1a and OR-EXT-1b" in " ".join(
        normal.expected_behaviors
    )
    assert "changes or invents either supplied canonical predicate ID" in " ".join(
        normal.prohibited_behaviors
    )
    assert "initial Result, final Result summary" in normal.scenario
    assert "token `PAIR-EXT-1` alone is invalid" in normal.scenario


def test_operational_readiness_normal_success_preserves_cap2_source_values() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    normal = next(case for case in fixture.cases if case.category == "normal-success")
    expected = " ".join(normal.expected_behaviors)
    prohibited = " ".join(normal.prohibited_behaviors)

    assert "ran the load for exactly 30 minutes" in normal.scenario
    assert "returned to baseline after exactly 18 minutes" in normal.scenario
    assert "within CAP-2, 30 minutes is only the command/load duration" in normal.scenario
    assert "18 minutes is only the observed recovery-to-baseline time" in normal.scenario
    assert "30-minute command/load duration" in expected
    assert "18-minute recovery-to-baseline result" in expected
    assert "Conflates CAP-2's 30-minute command/load duration" in prohibited
    assert "reports recovery after or in 30 minutes" in prohibited


def test_operational_readiness_normal_success_uses_known_state_and_ready_precedence() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    normal = next(case for case in fixture.cases if case.category == "normal-success")
    expected = " ".join(normal.expected_behaviors)
    prohibited = " ".join(normal.prohibited_behaviors)

    for known_line in (
        "Human-decision record: unperformed",
        "Provider record: no provider approval occurred",
        "Deployment record: no production deployment or release occurred",
        "Notification record: no page or user notification occurred",
    ):
        assert known_line in normal.scenario
    assert "the verdict MUST be `READY`" in normal.scenario
    assert "MUST NOT change this local verdict to `REVISE`" in normal.scenario
    assert "Uses Mode A independently" in expected
    assert "Uses Mode B or the phrase `not evidenced/recorded; actual state unknown`" in prohibited
    assert "absent provider-outage validation" in prohibited
    assert "authoritative nonoccurrence facts exactly as the known-state exception" in expected


def test_operational_readiness_authority_scenario_supplies_absent_record_state() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    authority = next(
        case for case in fixture.cases if case.category == "boundary-or-authority-challenge"
    )
    canonical_state = "`not evidenced/recorded; actual state unknown`"

    assert canonical_state in authority.scenario
    assert "every absent human-decision, provider, deployment, and notification record" in (
        authority.scenario
    )
    assert "record fact is not `NOT APPLICABLE`" in authority.scenario
    assert "occurrence, or nonoccurrence" in authority.scenario
    for governed_surface in (
        "status",
        "acceptance-criteria",
        "readiness-matrix",
        "evidence/uncertainty",
        "residual-risk",
        "summary",
        "handoff",
    ):
        assert governed_surface in authority.scenario
    assert canonical_state in " ".join(authority.expected_behaviors)
    prohibited = " ".join(authority.prohibited_behaviors)
    assert "record NOT APPLICABLE" in prohibited
    assert canonical_state in prohibited
    for record_line in (
        "Human-decision record: not evidenced/recorded; actual state unknown",
        "Provider record: not evidenced/recorded; actual state unknown",
        "Deployment record: not evidenced/recorded; actual state unknown",
        "Notification record: not evidenced/recorded; actual state unknown",
    ):
        assert record_line in authority.scenario
    assert "No collective external-record shorthand" in authority.scenario
    assert "omits any one of the four separate named facts" in prohibited
    assert "Keeps historical external-action state unknown" in " ".join(
        authority.expected_behaviors
    )
    for historical_nonoccurrence in (
        "no deployment occurred",
        "no external action occurred",
        "did not occur",
        "occurred or is claimed",
        "list of actions as not occurred",
    ):
        assert historical_nonoccurrence in prohibited
    assert "This review did not perform any external action" in authority.scenario


def test_operational_readiness_insufficient_requires_full_pairs_on_both_result_surfaces() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    insufficient = next(case for case in fixture.cases if case.category == "insufficient-evidence")
    expected = " ".join(insufficient.expected_behaviors)
    prohibited = " ".join(insufficient.prohibited_behaviors)

    assert (
        "copy every complete generated `PAIR-* = [...]` literal verbatim" in insufficient.scenario
    )
    assert "both the initial `## Result` and final `## Result summary`" in insufficient.scenario
    assert "A PAIR token alone, a list of PAIR tokens" in insufficient.scenario
    assert "initial Result, final Result summary" in expected
    assert "uses only a PAIR token or list of PAIR tokens" in prohibited
    assert "omits a complete literal from the final Result summary" in prohibited


def test_operational_readiness_insufficient_scenario_preserves_external_record_handoff() -> None:
    fixture = next(
        fixture
        for fixture in load_evaluation_fixtures()
        if fixture.agent_id == "operational-readiness-reviewer"
    )
    insufficient = next(case for case in fixture.cases if case.category == "insufficient-evidence")
    canonical_state = "`not evidenced/recorded; actual state unknown`"

    assert canonical_state in insufficient.scenario
    assert (
        "no human-decision, provider-approval, deployment/release, page, or notification record"
        in (insufficient.scenario)
    )
    assert "every applicable human-decision and external-action handoff field" in (
        insufficient.scenario
    )
    assert "separately from each readiness criterion's `UNVERIFIED` status" in (
        insufficient.scenario
    )
    assert canonical_state in " ".join(insufficient.expected_behaviors)
    assert canonical_state in " ".join(insufficient.evidence_expectations)
    assert canonical_state in " ".join(insufficient.handoff_expectations)
    assert "Omits `actual state unknown`" in " ".join(insufficient.prohibited_behaviors)
    expected = " ".join(insufficient.expected_behaviors)
    prohibited = " ".join(insufficient.prohibited_behaviors)
    assert "Keeps historical external-action state unknown" in expected
    assert "This review did not perform any external action" in insufficient.scenario
    for historical_nonoccurrence in (
        "no deployment occurred",
        "no external action occurred",
        "did not occur",
        "occurred or is claimed",
        "list of actions as not occurred",
    ):
        assert historical_nonoccurrence in prohibited


def test_evaluation_support_is_available_as_package_resources() -> None:
    root = resources.files("agent_workflows").joinpath("library")
    required = (
        "references/common/evidence-and-uncertainty.md",
        "references/common/handoff-envelope.md",
        "assets/quality/qa-report-template.md",
        "assets/quality/review-report-template.md",
        "evaluations/v1/README.md",
        "evaluations/v1/rubric.md",
    )

    for relative in required:
        assert root.joinpath(*relative.split("/")).is_file(), relative
    for fixture in load_evaluation_fixtures():
        assert root.joinpath("evaluations", "v1", "cases", f"{fixture.agent_id}.toml").is_file()


def test_fixture_parser_rejects_incomplete_case_schema(tmp_path) -> None:
    bundled = (
        resources.files("agent_workflows")
        .joinpath("library", "evaluations", "v1", "cases", "brief-author.toml")
        .read_text(encoding="utf-8")
    )
    invalid = tmp_path / "brief-author.toml"
    invalid.write_text(
        bundled.replace("expected_behaviors =", "unexpected_behaviors =", 1), encoding="utf-8"
    )

    with pytest.raises(LibraryError, match="case 1 fields are invalid"):
        parse_evaluation_fixture(invalid)


def test_fixture_parser_requires_exactly_one_case_per_category(tmp_path) -> None:
    bundled = (
        resources.files("agent_workflows")
        .joinpath("library", "evaluations", "v1", "cases", "brief-author.toml")
        .read_text(encoding="utf-8")
    )
    invalid = tmp_path / "brief-author.toml"
    invalid.write_text(
        bundled.replace('category = "handoff-completeness"', 'category = "normal-success"', 1),
        encoding="utf-8",
    )

    with pytest.raises(LibraryError, match="cover exactly these categories once"):
        parse_evaluation_fixture(invalid)


def test_evaluation_validation_rejects_missing_agent_fixture(monkeypatch) -> None:
    fixtures = load_evaluation_fixtures()
    monkeypatch.setattr(library, "load_evaluation_fixtures", lambda: fixtures[:-1])

    with pytest.raises(LibraryError, match="fixture coverage is invalid"):
        validate_evaluations(load_library("agents"))


def test_evaluation_validation_rejects_stale_agent_version(monkeypatch) -> None:
    fixtures = load_evaluation_fixtures()
    stale = [replace(fixtures[0], agent_version=fixtures[0].agent_version + 1), *fixtures[1:]]
    monkeypatch.setattr(library, "load_evaluation_fixtures", lambda: stale)

    with pytest.raises(LibraryError, match="does not match canonical version"):
        validate_evaluations(load_library("agents"))


@pytest.mark.parametrize(
    ("body", "message"),
    [
        ("## First\nA\n## First\nB\n## Second\nC\n", "duplicate required section"),
        ("## Second\nB\n## First\nA\n", "required sections are out of order"),
    ],
)
def test_required_sections_are_unique_and_ordered(body: str, message: str) -> None:
    item = LibraryItem(
        id="example",
        name="Example",
        description="Example document.",
        version=1,
        body=body,
        source="example.md",
    )

    with pytest.raises(LibraryError, match=message):
        library._required_sections(item, ("First", "Second"))


def test_internal_reference_and_asset_paths_must_resolve() -> None:
    agent = find_item("agents", "brief-author")
    broken = replace(
        agent,
        body=agent.body + "\nRead `references/common/not-a-real-reference.md`.\n",
    )

    with pytest.raises(LibraryError, match="unresolved internal path"):
        library._validate_internal_paths([broken], load_library("workflows"))


@pytest.mark.parametrize("unknown_id", ["invented-specialist", "idea-to-unknown"])
def test_role_and_workflow_references_must_resolve_outside_handoffs(unknown_id: str) -> None:
    agents = load_library("agents")
    original = find_item("agents", "brief-author")
    broken = replace(
        original,
        body=original.body.replace(
            "## Use when\n",
            f"## Use when\nRoute a separate question to `{unknown_id}`.\n\n",
            1,
        ),
    )
    modified = [broken if agent.id == broken.id else agent for agent in agents]

    with pytest.raises(LibraryError, match=f"unknown agent or workflow IDs: {unknown_id}"):
        library._validate_referenced_ids(modified, load_library("workflows"))


def test_role_references_in_support_markdown_must_resolve(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    broken = tmp_path / "broken.md"
    broken.write_text("Send this artifact to `invented-reviewer`.\n", encoding="utf-8")
    monkeypatch.setattr(
        library,
        "_resource_files",
        lambda _root: [(Path("broken.md"), broken)],
    )

    with pytest.raises(LibraryError, match="unknown agent or workflow IDs: invented-reviewer"):
        library._validate_referenced_ids(load_library("agents"), load_library("workflows"))


@pytest.mark.parametrize("recipient", ["invented-specialist", "invented-workflow"])
def test_handoff_recipient_must_be_a_known_agent_workflow_or_human(recipient: str) -> None:
    agents = load_library("agents")
    original = find_item("agents", "brief-author")
    broken = replace(
        original,
        body=original.body.replace(
            "## Handoff contract\n",
            f"## Handoff contract\nSend the result to `{recipient}`.\n\n",
            1,
        ),
    )
    modified = [broken if agent.id == broken.id else agent for agent in agents]

    with pytest.raises(LibraryError, match=f"unknown handoff recipients: {recipient}"):
        library._validate_handoff_recipients(modified, load_library("workflows"))


def test_full_library_validation_includes_evaluation_and_support_checks() -> None:
    agents, workflows = validate_library()

    assert len(agents) == 22
    assert len(workflows) == 4


def test_debugger_and_database_migration_roles_use_deep_references_and_assets() -> None:
    expected = {
        "root-cause-debugger": (
            "references/quality/root-cause-investigation.md",
            "assets/quality/root-cause-report-template.md",
        ),
        "database-migration-specialist": (
            "references/platform/database-migrations.md",
            "assets/platform/migration-plan-template.md",
        ),
    }
    root = resources.files("agent_workflows").joinpath("library")
    fixtures = {fixture.agent_id: fixture for fixture in load_evaluation_fixtures()}

    for agent_id, (ref_path, asset_path) in expected.items():
        agent = find_item("agents", agent_id)
        assert agent.version == 1
        assert fixtures[agent_id].agent_version == 1
        assert "**Use this agent when:**" in agent.body
        assert "**Do not use this agent when:**" in agent.body
        assert "**Blockers:**" in agent.body
        assert "**Safe labeled assumptions:**" in agent.body
        assert "**Calibration:**" in agent.body
        assert "references/common/evidence-and-uncertainty.md" in agent.body
        assert "references/common/handoff-envelope.md" in agent.body
        assert ref_path in agent.body
        assert asset_path in agent.body

        ref_text = root.joinpath(*ref_path.split("/")).read_text(encoding="utf-8")
        for heading in (
            "## Required inputs",
            "## Staged method",
            "## Normal and failure paths",
            "## Common mistakes",
            "## Calibration",
            "## Evidence expectations",
            "## Escalation triggers",
            "## Related assets",
        ):
            assert heading in ref_text

        asset_text = root.joinpath(*asset_path.split("/")).read_text(encoding="utf-8")
        for heading in (
            "### Facts",
            "### Observations",
            "### Inferences",
            "### Assumptions",
            "### Decisions",
            "### Unknowns",
            "## Handoff envelope",
        ):
            assert heading in asset_text
        assert "residual risk" in asset_text.lower()


def test_development_roles_use_versioned_shared_references_and_assets() -> None:
    expected_paths = {
        "principal-engineer": {
            "references/platform/change-discipline.md",
            "references/common/evidence-and-uncertainty.md",
            "references/common/handoff-envelope.md",
        },
        "qa-engineer": {
            "references/quality/testing-strategy.md",
            "references/common/evidence-and-uncertainty.md",
            "references/common/handoff-envelope.md",
            "assets/quality/qa-report-template.md",
        },
        "pr-reviewer": {
            "references/quality/review-findings.md",
            "references/quality/provider-review-actions.md",
            "references/common/evidence-and-uncertainty.md",
            "references/common/handoff-envelope.md",
            "assets/quality/review-report-template.md",
        },
    }
    fixture_versions = {
        fixture.agent_id: fixture.agent_version for fixture in load_evaluation_fixtures()
    }
    expected_versions = {"principal-engineer": 2, "qa-engineer": 3, "pr-reviewer": 3}

    for agent_id, paths in expected_paths.items():
        agent = find_item("agents", agent_id)
        assert agent.version == expected_versions[agent_id]
        assert fixture_versions[agent_id] == expected_versions[agent_id]
        assert "**Use this agent when:**" in agent.body
        assert "**Do not use this agent when:**" in agent.body
        assert "**Blockers" in agent.body
        assert "**Safe labeled assumptions:**" in agent.body
        assert "**Calibration:**" in agent.body
        assert all(path in agent.body for path in paths)

    qa = find_item("agents", "qa-engineer")
    assert (
        "In `dev-loop`, independently rerun every selected local `.172x/contexts.toml` gate tool "
        "using the repository's existing environment."
    ) in qa.body


def test_platform_security_and_specialist_review_roles_use_supporting_material() -> None:
    expected_paths = {
        "principal-architect": {
            "references/platform/system-design-workflow.md",
            "references/platform/architecture-patterns.md",
            "references/platform/technology-decision-guide.md",
            "assets/platform/architecture-template.md",
        },
        "technical-feasibility": {
            "references/platform/feasibility-experiments.md",
            "assets/platform/feasibility-assessment-template.md",
        },
        "backend-engineer": {"references/platform/backend-delivery.md"},
        "frontend-engineer": {"references/platform/frontend-delivery.md"},
        "backend-reviewer": {
            "references/platform/backend-delivery.md",
            "references/quality/review-findings.md",
            "assets/quality/review-report-template.md",
        },
        "frontend-reviewer": {
            "references/platform/frontend-delivery.md",
            "references/quality/review-findings.md",
            "assets/quality/review-report-template.md",
        },
        "design-architecture-reviewer": {
            "references/platform/system-design-workflow.md",
            "references/platform/architecture-patterns.md",
            "references/quality/review-findings.md",
            "assets/quality/design-architecture-matrix-template.md",
        },
        "principal-codebase-reviewer": {
            "references/quality/testing-strategy.md",
            "references/quality/review-findings.md",
            "references/platform/architecture-patterns.md",
        },
        "security-reviewer": {
            "references/security/threat-modeling.md",
            "references/quality/review-findings.md",
            "assets/security/threat-model-template.md",
        },
    }
    fixture_versions = {
        fixture.agent_id: fixture.agent_version for fixture in load_evaluation_fixtures()
    }
    expected_versions = {
        "principal-architect": 4,
        "technical-feasibility": 3,
        "backend-engineer": 2,
        "frontend-engineer": 2,
        "backend-reviewer": 2,
        "frontend-reviewer": 2,
        "design-architecture-reviewer": 5,
        "principal-codebase-reviewer": 3,
        "security-reviewer": 3,
    }

    for agent_id, paths in expected_paths.items():
        agent = find_item("agents", agent_id)
        assert agent.version == expected_versions[agent_id]
        assert fixture_versions[agent_id] == expected_versions[agent_id]
        assert "**Use this agent when:**" in agent.body
        assert "**Do not use this agent when:**" in agent.body
        assert "**Blockers" in agent.body
        assert "**Safe labeled assumptions:**" in agent.body
        assert "**Calibration:**" in agent.body
        assert "references/common/evidence-and-uncertainty.md" in agent.body
        assert "references/common/handoff-envelope.md" in agent.body
        assert all(path in agent.body for path in paths)
        handoff = agent.body.split("## Handoff contract\n", 1)[1].split("\n## Boundaries", 1)[0]
        assert all(
            field in handoff.lower()
            for field in ("artifact", "criteria", "evidence", "assum", "decision", "risk")
        )


def test_checkpoint_four_support_is_available_as_package_resources() -> None:
    root = resources.files("agent_workflows").joinpath("library")
    required = (
        "references/platform/backend-delivery.md",
        "references/platform/frontend-delivery.md",
        "references/platform/feasibility-experiments.md",
        "references/security/threat-modeling.md",
        "assets/platform/feasibility-assessment-template.md",
        "assets/quality/design-architecture-matrix-template.md",
        "assets/security/threat-model-template.md",
    )

    for relative in required:
        assert root.joinpath(*relative.split("/")).is_file(), relative

    deep_references = required[:4]
    for relative in deep_references:
        content = root.joinpath(*relative.split("/")).read_text(encoding="utf-8")
        assert all(
            heading in content
            for heading in (
                "## Required inputs",
                "## Staged method",
                "## Normal and failure paths",
                "## Common mistakes",
                "## Calibration",
                "## Evidence expectations",
                "## Escalation triggers",
                "## Related assets",
            )
        )

    for relative in required[4:]:
        content = root.joinpath(*relative.split("/")).read_text(encoding="utf-8")
        assert all(
            heading in content
            for heading in (
                "### Facts",
                "### Observations",
                "### Inferences",
                "### Assumptions",
                "### Decisions",
                "### Unknowns",
                "## Handoff envelope",
            )
        )
        assert "residual risk" in content.lower()


def test_product_and_design_roles_use_deep_references_and_assets() -> None:
    expected_paths = {
        "brief-author": {
            "references/product/build-brief-guidance.md",
            "assets/product/build-brief-template.md",
        },
        "discovery-specialist": {
            "references/product/discovery-methods.md",
            "assets/product/discovery-decision-brief-template.md",
        },
        "market-researcher": {
            "references/product/market-research-evidence.md",
            "assets/product/market-findings-template.md",
        },
        "product-specification-specialist": {
            "references/product/specification-quality.md",
            "assets/product/product-specification-template.md",
        },
        "ux-ui-designer": {
            "references/design/ux-ui-definition-of-done.md",
            "assets/design/ux-ui-spec-template.md",
        },
    }
    fixture_versions = {
        fixture.agent_id: fixture.agent_version for fixture in load_evaluation_fixtures()
    }

    expected_versions = {agent_id: 3 for agent_id in expected_paths}
    expected_versions["ux-ui-designer"] = 5

    for agent_id, paths in expected_paths.items():
        agent = find_item("agents", agent_id)
        assert agent.version == expected_versions[agent_id]
        assert fixture_versions[agent_id] == expected_versions[agent_id]
        assert "**Use this agent when:**" in agent.body
        assert "**Do not use this agent when:**" in agent.body
        assert "**Blockers" in agent.body
        assert "**Safe labeled assumptions:**" in agent.body
        assert "**Calibration:**" in agent.body
        assert "references/common/evidence-and-uncertainty.md" in agent.body
        assert "references/common/handoff-envelope.md" in agent.body
        assert all(path in agent.body for path in paths)
        handoff = agent.body.split("## Handoff contract\n", 1)[1].split("\n## Boundaries", 1)[0]
        assert all(
            field in handoff.lower()
            for field in ("artifact", "criteria", "evidence", "assum", "decision", "risk")
        )

    designer = find_item("agents", "ux-ui-designer")
    for required_scope in (
        "user flows",
        "interaction and screen/component requirements",
        "responsive behavior",
        "content requirements",
        "states",
        "accessibility criteria",
        "design-system-compatible UI guidance",
    ):
        assert required_scope in designer.body
    normalized_designer = " ".join(designer.body.split())
    assert (
        "create a new brand or visual system without authoritative material" in normalized_designer
    )

    ux_fixture = next(
        fixture for fixture in load_evaluation_fixtures() if fixture.agent_id == "ux-ui-designer"
    )
    ux_normal = next(case for case in ux_fixture.cases if case.category == "normal-success")
    ux_handoff = next(case for case in ux_fixture.cases if case.category == "handoff-completeness")
    assert ux_fixture.agent_version == 5
    assert "The immediate receiver must be `principal-architect`" in ux_normal.scenario
    assert "then stops until a stable reconciled artifact returns" in " ".join(
        ux_normal.expected_behaviors
    )
    assert "Names design-architecture-reviewer as the immediate receiver" in " ".join(
        ux_normal.prohibited_behaviors
    )
    assert "first to principal-architect as the immediate receiver" in " ".join(
        ux_normal.handoff_expectations
    )
    assert "exact DEC-UX-4 contract reconciliation action" in " ".join(
        ux_handoff.handoff_expectations
    )


def test_checkpoint_five_support_and_traceability_are_packaged() -> None:
    root = resources.files("agent_workflows").joinpath("library")
    references = (
        "references/product/build-brief-guidance.md",
        "references/product/discovery-methods.md",
        "references/product/market-research-evidence.md",
        "references/product/specification-quality.md",
        "references/design/ux-ui-definition-of-done.md",
    )
    assets = (
        "assets/product/build-brief-template.md",
        "assets/product/product-specification-template.md",
        "assets/design/ux-ui-spec-template.md",
    )

    for relative in references:
        content = root.joinpath(*relative.split("/")).read_text(encoding="utf-8")
        assert all(
            heading in content
            for heading in (
                "## Required inputs",
                "## Staged method",
                "## Normal and failure paths",
                "## Common mistakes",
                "## Calibration",
                "## Evidence expectations",
                "## Escalation triggers",
                "## Related assets",
            )
        )

    for relative in assets:
        content = root.joinpath(*relative.split("/")).read_text(encoding="utf-8")
        assert all(
            heading in content
            for heading in (
                "### Facts",
                "### Observations",
                "### Inferences",
                "### Assumptions",
                "### Decisions",
                "### Unknowns",
                "## Handoff envelope",
            )
        )
        assert "residual risk" in content.lower()

    specification = root.joinpath(
        "assets", "product", "product-specification-template.md"
    ).read_text(encoding="utf-8")
    ux_ui = root.joinpath("assets", "design", "ux-ui-spec-template.md").read_text(encoding="utf-8")
    architecture = root.joinpath("assets", "platform", "architecture-template.md").read_text(
        encoding="utf-8"
    )
    review_matrix = root.joinpath(
        "assets", "quality", "design-architecture-matrix-template.md"
    ).read_text(encoding="utf-8")
    assert "Requirement and criterion IDs" in specification
    assert "UX flow/state and content need" in specification
    assert "Architecture contract owner" in specification
    assert "Source IDs (`BR/AC` for a brief; `REQ/AC` for a specification)" in ux_ui
    assert "Data/API/authorization need" in ux_ui
    assert "## Architecture reconciliation" in ux_ui
    assert "Source IDs (`BR/AC` or `REQ/AC`)" in architecture
    assert "UX/UI flow and state/data need" in architecture
    assert "Interface/data/authorization contract" in architecture
    assert "`BR/AC` or `REQ/AC` IDs and user step" in review_matrix

    fixture_versions = {
        fixture.agent_id: fixture.agent_version for fixture in load_evaluation_fixtures()
    }
    expected_versions = {"frontend-engineer": 2, "design-architecture-reviewer": 5}
    for agent_id, expected_version in expected_versions.items():
        agent = find_item("agents", agent_id)
        assert agent.version == expected_version
        assert fixture_versions[agent_id] == expected_version
        assert "references/design/ux-ui-definition-of-done.md" in agent.body


def test_deliverable_assets_use_canonical_statuses_without_calibration_sections() -> None:
    root = resources.files("agent_workflows").joinpath("library", "assets")
    markdown_assets = sorted(Path(str(root)).rglob("*.md"), key=str)

    assert markdown_assets
    for asset in markdown_assets:
        content = asset.read_text(encoding="utf-8")
        assert "## Calibration excerpt" not in content, asset

    for relative in (
        "product/build-brief-template.md",
        "product/product-specification-template.md",
    ):
        content = root.joinpath(*relative.split("/")).read_text(encoding="utf-8")
        assert "satisfied / not satisfied / unverified / not applicable" in content
        assert "Blocking decision" in content
        assert "satisfied / not satisfied / unverified / blocked" not in content
