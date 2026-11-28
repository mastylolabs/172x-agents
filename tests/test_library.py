import re
from pathlib import Path

import pytest

from agent_workflows.library import (
    LibraryError,
    domains,
    find_item,
    load_workflows,
    parse_markdown,
    validate_library,
)


def test_bundled_library_validates() -> None:
    agents, workflows = validate_library()

    assert [agent.id for agent in agents] == sorted(agent.id for agent in agents)
    assert {workflow.id for workflow in workflows} == {
        "dev",
        "dev-loop",
        "idea-to-build",
        "idea-to-product",
    }
    assert len(agents) == 20
    assert all(workflow.version == 3 for workflow in workflows)


def test_domains_are_markdown_defined_and_cover_each_agent_once() -> None:
    grouped = domains()

    assert list(grouped) == ["Product", "Design", "Platform", "Quality", "Security"]
    assert [agent.id for agent in grouped["Product"]] == [
        "brief-author",
        "discovery-specialist",
        "market-researcher",
        "product-specification-specialist",
    ]
    assert [agent.id for agent in grouped["Platform"]] == [
        "backend-engineer",
        "frontend-engineer",
        "principal-architect",
        "principal-engineer",
        "principal-infrastructure-architect",
        "technical-feasibility",
    ]
    assert [agent.id for agent in grouped["Quality"]] == [
        "backend-reviewer",
        "design-architecture-reviewer",
        "frontend-reviewer",
        "operational-readiness-reviewer",
        "pr-reviewer",
        "principal-codebase-reviewer",
        "qa-engineer",
    ]
    assert [agent.id for agent in grouped["Security"]] == [
        "security-reviewer",
        "threat-modeling-specialist",
    ]


def test_dev_loop_defines_the_experimental_guarded_handoff_contract() -> None:
    workflow = find_item("workflows", "dev-loop")
    normalized = " ".join(workflow.body.split())

    assert "`brief-author`" in workflow.body
    assert "No change-request number is an input" in workflow.body
    assert "every tool selected in the active local context" in workflow.body
    assert "`MF` (Must Fix), `NH` (Nice to Have), or `Q`" in normalized
    assert "at most two review-return trips" in normalized
    assert "developer explicitly activates the current project locally" in workflow.body
    assert "`.172x/contexts.toml` activation entry" in workflow.body
    assert (
        "The current prompt-only coordinator does not yet guarantee exactly-once delegation or "
        "reliable bounded completion."
    ) in normalized
    assert "assets/quality/qa-report-template.md" in workflow.body
    assert "assets/quality/review-report-template.md" in workflow.body
    participants = workflow.body.split("## Participating agents\n", 1)[1].split("\n## Flow", 1)[0]
    assert participants.splitlines() == [
        "- `brief-author`",
        "- `principal-engineer`",
        "- `qa-engineer`",
        "- `pr-reviewer`",
    ]
    assert "route it to `idea-to-build` or `idea-to-product`" in normalized
    assert "do not add an ad hoc specialist branch to `dev-loop`" in normalized
    assert "The task remained within the bounded workflow" in normalized


def test_idea_to_product_has_a_bounded_implementation_feedback_loop() -> None:
    workflow = find_item("workflows", "idea-to-product")
    normalized = " ".join(workflow.body.split())

    assert "each post-build return consumes one implementation feedback cycle" in normalized
    assert "After three cycles, stop and escalate to the human" in normalized
    assert "without silently dropping or weakening criteria" in normalized


def test_idea_workflows_compose_prebuild_and_post_qa_contracts() -> None:
    idea_to_build = find_item("workflows", "idea-to-build")
    idea_to_product = find_item("workflows", "idea-to-product")
    build_flow = idea_to_build.body.split("## Flow\n", 1)[1].split("\n## Parallel work", 1)[0]
    product_flow = idea_to_product.body.split("## Flow\n", 1)[1].split("\n## Parallel work", 1)[0]

    assert "`BR-*` constraints/outcomes" in build_flow
    assert "trace its `BR/AC` IDs" in build_flow
    assert "stable `REQ-*` requirement and `AC-*` criterion IDs" in product_flow
    assert "trace `REQ/AC` IDs" in product_flow

    for flow in (build_flow, product_flow):
        assert flow.index("`principal-architect`") < flow.index(
            "`principal-infrastructure-architect`"
        )
        assert flow.index("`principal-infrastructure-architect`") < flow.index(
            "`design-architecture-reviewer`"
        )
        assert flow.index("`threat-modeling-specialist`") < flow.index(
            "`design-architecture-reviewer`"
        )
        assert flow.index("explicit human build gate") < flow.index("`frontend-engineer`")
        assert flow.index("`qa-engineer`") < flow.index("`security-reviewer`")
        assert flow.index("`operational-readiness-reviewer`") < flow.index("`pr-reviewer`")


def test_cross_role_handoffs_preserve_invoking_workflow() -> None:
    qa = find_item("agents", "qa-engineer")
    feasibility = find_item("agents", "technical-feasibility")
    security = find_item("agents", "security-reviewer")

    qa_normalized = " ".join(qa.body.split())
    feasibility_normalized = " ".join(feasibility.body.split())
    security_normalized = " ".join(security.body.split())
    assert "next review owner or independent reviewer set declared by the invoking workflow" in (
        qa_normalized
    )
    assert "In an idea workflow, first send PASS evidence" in qa_normalized
    assert "In `dev` or `dev-loop`, send directly to `pr-reviewer`" in qa_normalized
    assert (
        "Return the identified assessment to the invoking decision owner" in feasibility_normalized
    )
    assert "do not route the result backward into product specification" in feasibility_normalized
    assert "send `pr-reviewer` the threat-model artifact" in security_normalized
    assert "Create a separate human handoff only when policy" in security_normalized


def test_codex_skill_prevents_duplicate_stage_delegations() -> None:
    from importlib import resources

    skill = (
        resources.files("agent_workflows")
        .joinpath("library", "codex", "SKILL.md")
        .read_text(encoding="utf-8")
    )

    assert "Dispatch exactly one active delegation" in skill
    assert "Do not dispatch a second `brief-author` agent" in skill
    assert "`references/common/handoff-envelope.md`" in skill
    assert "## Evidence and uncertainty" in skill
    assert "## Decisions and residual risks" in skill
    assert "Human/external-action state" in skill
    assert (
        "The current prompt-only coordinator does not yet guarantee exactly-once delegation or "
        "reliable bounded completion."
    ) in skill
    assert "including `custom/`" not in skill
    assert "`use <workflow>`: Confirm the named bundled workflow" in skill


def test_codex_skill_exposes_the_172x_catalog_front_door() -> None:
    from importlib import resources

    skill = (
        resources.files("agent_workflows")
        .joinpath("library", "codex", "SKILL.md")
        .read_text(encoding="utf-8")
    )

    assert "name: 172x" in skill
    assert "`list`: Read the installed references and show two compact catalogs" in skill
    assert "Run a workflow with: $172x run <workflow-id>" in skill


def test_principal_architect_has_pattern_guidance_and_mermaid_assets() -> None:
    from importlib import resources

    architect = find_item("agents", "principal-architect")
    patterns = (
        resources.files("agent_workflows")
        .joinpath("library", "references", "platform", "architecture-patterns.md")
        .read_text(encoding="utf-8")
    )
    assert architect.relative_path == "platform/principal-architect.md"
    assert "architecture-patterns.md" in architect.body
    assert "system-context-template.mmd" in architect.body
    for pattern in ("Modular monolith", "Ports and adapters", "Pub/sub", "Event sourcing"):
        assert f"## {pattern}" in patterns
    assert (
        resources.files("agent_workflows")
        .joinpath("library", "assets", "platform", "event-flow-template.mmd")
        .is_file()
    )


def test_principal_infrastructure_architect_has_cost_and_aws_poc_support() -> None:
    from importlib import resources

    architect = find_item("agents", "principal-infrastructure-architect")
    library = resources.files("agent_workflows").joinpath("library")
    aws = library.joinpath("references", "platform", "aws-development-and-poc.md").read_text(
        encoding="utf-8"
    )
    method = library.joinpath(
        "references", "platform", "infrastructure-decision-method.md"
    ).read_text(encoding="utf-8")
    asset = library.joinpath(
        "assets", "platform", "infrastructure-assessment-template.md"
    ).read_text(encoding="utf-8")

    assert architect.relative_path == "platform/principal-infrastructure-architect.md"
    assert architect.version == 3
    for path in (
        "references/platform/infrastructure-decision-method.md",
        "references/platform/cloud-cost-estimation.md",
        "references/platform/aws-development-and-poc.md",
        "assets/platform/infrastructure-assessment-template.md",
    ):
        assert path in architect.body
    assert "https://github.com/floci-io/floci" in aws
    assert "Real-AWS test still required" in aws
    assert "quick directional assessment" in architect.body
    assert "Quick directional assessment" in method
    assert "quick directional assessment" in asset
    for heading in (
        "## Evidence and uncertainty",
        "## Cost estimate",
        "## POC and validation plan",
        "## Handoff envelope",
    ):
        assert heading in asset


def test_cloud_cost_model_separates_retained_bytes_from_billable_attempts() -> None:
    from importlib import resources

    reference = (
        resources.files("agent_workflows")
        .joinpath("library", "references", "platform", "cloud-cost-estimation.md")
        .read_text(encoding="utf-8")
    )

    assert "retry_or_overhead_factor" not in reference
    assert "compression_ratio" not in reference
    assert "compressed_fraction" in reference
    assert "steady_stored_source_gb = 1.4336 × 1.05 × 1.0 = 1.50528 GB" in reference
    assert "projection_gb = 1.4336 × 0.25 × 0.30 = 0.10752 GB" in reference
    assert "attempted_write_requests = ceil(3,000 × 1 × 1.10) = 3,300 requests" in reference
    assert "The extra 300 attempted requests affect request usage only" in reference

    formula_symbols = {
        "accepted_events_month",
        "accepted_unique_events_day",
        "active_days_month",
        "accepted_payload_bytes_month",
        "mean_accepted_payload_bytes",
        "accepted_payload_gb_month",
        "provider_bytes_per_gb",
        "peak_concurrency",
        "peak_requests_second",
        "mean_duration_seconds",
        "steady_logical_source_gb",
        "accepted_payload_gb_day",
        "retention_days",
        "steady_stored_source_gb",
        "storage_overhead_multiplier",
        "stored_copy_multiplier",
        "projection_gb",
        "projection_fraction",
        "compressed_fraction",
        "backup_gb",
        "protected_source_gb",
        "backup_copy_factor",
        "planned_objects_written_month",
        "records_per_object",
        "attempted_write_requests",
        "writes_per_object",
        "write_attempt_multiplier",
        "attempted_read_requests",
        "planned_reads_month",
        "objects_per_read",
        "read_attempt_multiplier",
        "list_or_control_requests",
        "observed_or_assumed_operation_count",
        "operation_subtotal",
        "billable_units",
        "current_unit_price",
        "billable_scan_per_query",
        "provider_round",
        "actual_bytes_scanned",
        "scan_bytes_month",
        "query_count",
        "scan_tb_month",
        "provider_bytes_per_tb",
        "query_subtotal",
        "current_scan_price_per_tb",
        "function_requests",
        "source_events",
        "invocation_fanout",
        "retry_factor",
        "gb_seconds",
        "invocations",
        "allocated_memory_gb",
        "billable_duration_seconds",
        "function_subtotal",
        "request_units",
        "request_rate",
        "duration_rate",
        "billable_api_requests",
        "requests",
        "provider_payload_increment",
        "request_bytes",
        "response_bytes",
        "api_subtotal",
        "tiered_request_cost",
        "billable_transfer",
        "v_cpu_seconds",
        "task_count",
        "allocated_vcpu",
        "running_seconds",
        "memory_gb_seconds",
        "compute_subtotal",
        "vcpu_rate",
        "memory_rate",
        "monthly_resource_total",
        "monthly_tco",
        "recurring_support",
        "modeled_operating_labor",
        "first_period_total",
        "one_time_delivery_and_migration",
    }
    assert all(f"| `{symbol}` |" in reference for symbol in formula_symbols)
    assert "accepted unique payload bytes/day divided by `provider_bytes_per_gb`" in reference
    assert "Source GB inside backup scope before backup copies" in reference
    assert "Retained backup bytes/protected source byte" in reference
    assert "Attempted billable function invocations/planned function invocations" in reference


def test_architecture_assets_carry_decision_evidence_and_handoff_state() -> None:
    from importlib import resources

    library = resources.files("agent_workflows").joinpath("library")
    architecture = library.joinpath("assets", "platform", "architecture-template.md").read_text(
        encoding="utf-8"
    )
    adr = library.joinpath(
        "assets", "platform", "architecture-decision-record-template.md"
    ).read_text(encoding="utf-8")
    method = library.joinpath("references", "platform", "system-design-workflow.md").read_text(
        encoding="utf-8"
    )

    for content in (architecture, adr):
        for required in (
            "## Result and identity",
            "## Evidence and uncertainty",
            "## Acceptance-criteria status",
            "## Human and external-action state",
            "## Handoff envelope",
            "### Facts",
            "### Observations",
            "### Inferences",
            "### Assumptions",
            "### Decisions",
            "### Unknowns",
        ):
            assert required in content
        assert "Residual risk" in content or "Residual risks" in content
        assert "Security lifecycle" in content or "security lifecycle" in content

    assert "`assets/platform/system-context-template.mmd` only when" in architecture
    assert "`assets/platform/event-flow-template.mmd`" in architecture
    assert "Start with a system-context Mermaid diagram" not in method
    assert "only when a system-context diagram clarifies" in method


def test_architecture_and_ux_support_preserve_prebuild_source_and_gate_vocabulary() -> None:
    from importlib import resources

    library = resources.files("agent_workflows").joinpath("library")
    core_ids = (
        "principal-architect",
        "principal-infrastructure-architect",
        "ux-ui-designer",
        "design-architecture-reviewer",
        "threat-modeling-specialist",
    )
    cores = {agent_id: find_item("agents", agent_id).body for agent_id in core_ids}
    support_pattern = re.compile(r"`((?:references|assets)/[^`\s]+)`")
    pending = sorted({match for body in cores.values() for match in support_pattern.findall(body)})
    support: dict[str, str] = {}
    while pending:
        relative = pending.pop(0)
        if relative in support:
            continue
        source = library.joinpath(*relative.split("/"))
        assert source.is_file(), relative
        content = source.read_text(encoding="utf-8")
        support[relative] = content
        pending.extend(
            sorted(set(support_pattern.findall(content)) - support.keys() - set(pending))
        )

    required_closure = {
        "references/design/ux-ui-definition-of-done.md",
        "references/platform/system-design-workflow.md",
        "references/platform/architecture-patterns.md",
        "references/platform/technology-decision-guide.md",
        "references/platform/infrastructure-decision-method.md",
        "references/platform/aws-development-and-poc.md",
        "references/platform/feasibility-experiments.md",
        "references/security/preimplementation-threat-modeling.md",
        "references/common/evidence-and-uncertainty.md",
        "assets/design/ux-ui-spec-template.md",
        "assets/platform/architecture-template.md",
        "assets/platform/architecture-decision-record-template.md",
        "assets/platform/infrastructure-assessment-template.md",
        "assets/platform/feasibility-assessment-template.md",
        "assets/product/build-brief-template.md",
        "assets/product/product-specification-template.md",
        "assets/quality/design-architecture-matrix-template.md",
        "assets/security/threat-control-contract-template.md",
    }
    assert required_closure <= support.keys()

    source_consumers = {
        "references/design/ux-ui-definition-of-done.md",
        "references/platform/system-design-workflow.md",
        "references/platform/architecture-patterns.md",
        "references/platform/technology-decision-guide.md",
        "references/platform/infrastructure-decision-method.md",
        "references/platform/aws-development-and-poc.md",
        "references/platform/feasibility-experiments.md",
        "references/security/preimplementation-threat-modeling.md",
        "assets/design/ux-ui-spec-template.md",
        "assets/platform/architecture-template.md",
        "assets/platform/architecture-decision-record-template.md",
        "assets/platform/infrastructure-assessment-template.md",
        "assets/platform/feasibility-assessment-template.md",
        "assets/product/build-brief-template.md",
        "assets/quality/design-architecture-matrix-template.md",
        "assets/security/threat-control-contract-template.md",
    }
    for relative in source_consumers:
        content = support[relative]
        normalized = " ".join(content.split())
        assert "BR/AC" in content, relative
        assert "REQ/AC" in content, relative
        assert "pre-build gate state" in normalized, relative

    for agent_id, body in cores.items():
        assert "BR/AC" in body, agent_id
        assert "REQ/AC" in body, agent_id
        assert "pre-build gate state" in body, agent_id

    closure_text = " ".join("\n".join([*cores.values(), *support.values()]).split()).lower()
    for forbidden in (
        "approved product",
        "approved outcome",
        "approved behavior",
        "approved flow",
        "approved conditions",
        "approved deployment assumptions",
        "which data flows are approved",
        "approved product specification",
        "approved requirement",
        "material approved constraint",
        "approved measurement boundary",
        "approved inputs",
        "approved feasibility",
        "requirement/criterion id",
        "versioned product",
    ):
        assert forbidden not in closure_text, forbidden

    assert "authoritative input with recorded gate state" in cores["principal-architect"]
    assert "only after readiness is evidenced and the human actually approves" in " ".join(
        cores["ux-ui-designer"].split()
    )
    ux_core = " ".join(cores["ux-ui-designer"].split())
    ux_reference = " ".join(support["references/design/ux-ui-definition-of-done.md"].split())
    ux_asset = " ".join(support["assets/design/ux-ui-spec-template.md"].split())
    assert "the immediate handoff receiver must be `principal-architect`" in ux_core
    assert "Stop there" in ux_core
    assert "downstream only after `principal-architect` returns a stable reconciled artifact" in (
        ux_core
    )
    assert "send the artifact immediately to `principal-architect`" in ux_reference
    assert "do not name `design-architecture-reviewer` as the current receiver" in ux_reference
    assert "the immediate receiver is `principal-architect`" in ux_asset
    assert "Name `design-architecture-reviewer` only as the downstream receiver" in ux_asset
    architect_routing = " ".join(cores["principal-architect"].split())
    assert (
        "architecture is stable, independent readiness review is READY, and the human build gate "
        "actually passed"
    ) in architect_routing
    infrastructure_handoff = " ".join(
        cores["principal-infrastructure-architect"]
        .split("## Handoff contract", 1)[1]
        .split("## Boundaries", 1)[0]
        .split()
    )
    assert (
        infrastructure_handoff.index("returns READY")
        < infrastructure_handoff.index("human build gate actually passes")
        < infrastructure_handoff.index("`principal-engineer`")
    )
    ux_normal_path = " ".join(
        support["references/design/ux-ui-definition-of-done.md"]
        .split("## Normal and failure paths", 1)[1]
        .split("## Common mistakes", 1)[0]
        .split()
    )
    assert (
        ux_normal_path.index("READY")
        < ux_normal_path.index("human build gate actually passes")
        < ux_normal_path.index("`frontend-engineer`")
    )
    system_normal_path = " ".join(
        support["references/platform/system-design-workflow.md"]
        .split("## Normal and failure paths", 1)[1]
        .split("## Common mistakes", 1)[0]
        .split()
    )
    assert (
        "Implementation remains gated by an evidenced READY verdict and actual human build approval"
        in system_normal_path
    )


def test_provider_specific_depth_stays_out_of_pr_and_infrastructure_cores() -> None:
    pr_reviewer = find_item("agents", "pr-reviewer")
    infrastructure = find_item("agents", "principal-infrastructure-architect")

    assert "references/quality/provider-review-actions.md" in pr_reviewer.body
    assert "[[github.review.reviewers]]" not in pr_reviewer.body
    assert "agents github approve" not in pr_reviewer.body
    assert "Floci is one evidence-selected candidate" in " ".join(infrastructure.body.split())
    for vendor_detail in ("S3", "Parquet", "Lambda", "API Gateway"):
        assert vendor_detail not in infrastructure.body


def test_new_prebuild_and_release_readiness_roles_have_closed_support_contracts() -> None:
    from importlib import resources

    library = resources.files("agent_workflows").joinpath("library")
    threat = find_item("agents", "threat-modeling-specialist")
    operational = find_item("agents", "operational-readiness-reviewer")

    assert threat.relative_path == "security/threat-modeling-specialist.md"
    for path in (
        "references/security/preimplementation-threat-modeling.md",
        "assets/security/threat-control-contract-template.md",
        "references/common/evidence-and-uncertainty.md",
        "references/common/handoff-envelope.md",
    ):
        assert path in threat.body
        assert library.joinpath(*path.split("/")).is_file()

    assert operational.relative_path == "quality/operational-readiness-reviewer.md"
    for path in (
        "references/quality/operational-readiness-review.md",
        "assets/quality/operational-readiness-report-template.md",
        "references/common/evidence-and-uncertainty.md",
        "references/common/handoff-envelope.md",
    ):
        assert path in operational.body
        assert library.joinpath(*path.split("/")).is_file()


def test_new_role_cores_make_verdict_precedence_and_supplied_state_explicit() -> None:
    from importlib import resources

    library = resources.files("agent_workflows").joinpath("library")
    threat = find_item("agents", "threat-modeling-specialist")
    operational = find_item("agents", "operational-readiness-reviewer")
    threat_reference = library.joinpath(
        "references", "security", "preimplementation-threat-modeling.md"
    ).read_text(encoding="utf-8")
    threat_asset = library.joinpath(
        "assets", "security", "threat-control-contract-template.md"
    ).read_text(encoding="utf-8")
    operational_reference = library.joinpath(
        "references", "quality", "operational-readiness-review.md"
    ).read_text(encoding="utf-8")
    operational_asset = library.joinpath(
        "assets", "quality", "operational-readiness-report-template.md"
    ).read_text(encoding="utf-8")
    threat_core = " ".join(threat.body.split())
    operational_core = " ".join(operational.body.split())
    threat_reference = " ".join(threat_reference.split())
    threat_asset = " ".join(threat_asset.split())
    operational_reference = " ".join(operational_reference.split())
    operational_asset = " ".join(operational_asset.split())

    assert threat.version == 5
    assert "the overall verdict is BLOCKED" in threat_core
    assert "separately scoped handoff" in threat_core
    assert "do not downgrade the overall state to REVISE" in threat_reference
    assert "pending authorized decision request remains unresolved" in threat_core
    assert "pending decision request cannot support READY_FOR_REVIEW" in threat_reference
    assert "or explicit authorized decision request" not in threat_core
    assert "or explicit decision request" not in threat_reference
    assert "exact elements the authoritative source names" in threat_core
    assert "remain classification `UNKNOWN`" in threat_core
    assert "never cite a source for a class it does not state" in threat_core
    assert "including retention/deletion, encryption at rest or in transit" in threat_core
    assert "scanner or dependency timeout/failure behavior" in threat_core
    assert "scanner or dependency timeout/failure behavior" in threat_reference
    assert "unspecified, non-activated generic fields into authority blockers" in threat_core
    assert "queue identity, authorization, integrity, replay, retry, recovery" in threat_core
    assert "source-bound to exact named elements" in threat_asset
    assert (
        "an asset row, residual unknown, or handoff mention is not control coverage" in threat_asset
    )
    assert "unknown data classification or owner" not in threat_core
    lifecycle = (
        "design-architecture compatibility review → human build decision → if authorized, "
        "implementation → independent QA and postimplementation security evidence"
    )
    assert lifecycle in threat_core
    assert lifecycle in threat_reference
    assert lifecycle in threat_asset
    assert "an expected lifecycle evidence limit" in threat_core
    assert "never a defect or prerequisite" in threat_core
    assert "an expected lifecycle evidence limit" in threat_reference
    assert "never a defect or prerequisite" in threat_reference
    assert "must never say that missing implementation" in threat_asset
    assert "blocks build approval" in threat_asset

    assert operational.version == 11
    assert "QA PASS as a fact" in operational_core
    assert "not authority to relabel the supplied verdict UNVERIFIED" in operational_core
    assert "reviewer's inability to perform the shared-environment" in operational_core
    assert "not by themselves authority-only BLOCKED conditions" in operational_core
    assert "do not rewrite the supplied verdict as UNVERIFIED" in operational_reference
    assert (
        "existing responsible engineering or operations role can collect" in operational_reference
    )
    assert "return REVISE with that request" in operational_reference
    assert "external prerequisites beyond the reviewer's authority" not in operational_reference
    assert "omitted individual owner name is a routing gap" in operational_core
    assert "missing personal name" in operational_core
    assert "Missing correctable evidence or an individual owner name alone is not BLOCKED" in (
        operational_reference
    )
    assert "Do not infer an authority-only BLOCKED state" in operational_asset
    assert "every acceptance, readiness, recovery, capacity, risk, and handoff status surface" in (
        operational_core
    )
    assert "`NOT SATISFIED` only for an observed failed check" in operational_core
    assert "A bare specialist verdict or approval neither activates" in operational_core
    assert "not evidenced/recorded" in operational_core
    assert "absence of evidence is not proof of absence" in operational_core
    assert "Every activation row is a strict `yes` or `no` decision" in operational_reference
    assert "bare verdict or approval neither activates a dimension nor satisfies" in (
        operational_reference
    )
    assert "observed failed rehearsal is `NOT SATISFIED`" in operational_reference
    assert "absent or unrun rehearsal is `UNVERIFIED`" in operational_reference
    assert "Never turn lack of evidence into historical nonoccurrence" in operational_reference
    assert "Status invariant for every table, narrative summary, risk row, and handoff field" in (
        operational_asset
    )
    assert "Activated: exactly yes or no" in operational_asset
    assert "not evidenced/recorded; actual state unknown" in operational_asset
    assert "Preserve every authoritative supplied occurrence or nonoccurrence fact exactly" in (
        operational_core
    )
    assert "Never replace a supplied fact with unknown" in operational_core
    assert "one indivisible predicate" in operational_core
    assert "Never mark an overall concern `SATISFIED`" in operational_core
    assert "READY still requires every activated material predicate" in operational_core
    assert "preserve authoritative supplied occurrence and nonoccurrence facts exactly" in (
        operational_reference
    )
    assert "An aggregate concern cannot be `SATISFIED`" in operational_reference
    assert "does not permit an aggregate `SATISFIED` label" in operational_reference
    assert "never downgrade it to unknown" in operational_reference
    assert "Use one identified row per indivisible predicate" in operational_asset
    assert "State materiality and gate effect for every sub-item" in operational_asset
    assert "first copy any authoritative supplied occurrence or nonoccurrence fact exactly" in (
        operational_asset
    )
    assert "activate External dependencies as `yes`" in operational_core
    assert "two separately identified predicate rows" in operational_core
    assert "A combined row or narrative-only split is prohibited" in operational_core
    assert "canonical full-state mini-ledger entry" in operational_core
    assert "copy every complete generated entry verbatim" in operational_core
    assert "A pair token alone (for example `PAIR-1`)" in operational_core
    assert "External-dependency activation follows the supplied property" in operational_reference
    assert "the readiness matrix must emit two separately identified rows" in operational_reference
    assert "A combined row or a narrative-only split" in operational_reference
    assert "must contain two separately identified predicate rows" in operational_asset
    assert "External dependencies must be `yes`" in operational_asset
    assert "copy every complete generated entry verbatim" in operational_reference
    assert "The complete literal is canonical" in operational_asset
    assert "Keep criterion/readiness status separate" in operational_core
    assert (
        "A criterion status such as `UNVERIFIED` may accompany a record fact but never replaces it"
        in operational_core
    )
    assert "no-record-only prose, `NOT APPLICABLE`" in operational_reference
    assert "External-action/human-decision record invariant" in operational_asset
    assert "External-action/human-decision record fact when applicable" in operational_asset
    assert "complete block is exactly" in operational_core
    assert "A collective label such as “external records,”" in operational_core
    assert "both the initial `## Result` and final `## Result summary`" in operational_reference
    assert "command's run duration as an observed recovery result" in operational_asset
    assert "Mode A — authoritative known state" in operational_core
    assert "Mode B — absent record and no authoritative state" in operational_core
    assert "Choose per record; mixed modes are allowed" in operational_core
    assert "Never select Mode B globally" in operational_core
    assert "all four selected named lines" in operational_core
    assert "each in its own Mode A or Mode B state" in operational_core
    assert "This review did not perform any external action" in operational_core
    assert "historical external-action state remains unknown" in operational_reference
    assert "Never write `no deployment occurred`" in operational_asset
    assert "Mode A may reproduce an authoritative supplied" in operational_asset
    for historical_nonoccurrence in (
        "no deployment occurred",
        "no external action occurred",
        "did not occur",
        "occurred or is claimed",
        "list actions as not occurred",
    ):
        assert historical_nonoccurrence in operational_core
        assert historical_nonoccurrence in operational_reference
        assert historical_nonoccurrence in operational_asset
    assert "READY is mandatory" in operational_reference
    assert "does not turn this local verdict into REVISE" in operational_reference
    for governed_surface in (
        "status",
        "acceptance-criteria",
        "readiness-matrix",
        "evidence/uncertainty",
        "residual-risk",
        "summary",
        "handoff",
    ):
        assert governed_surface in operational_core
        assert governed_surface in operational_reference
        assert governed_surface in operational_asset
    pair_shape = (
        "PAIR-<number> = [<treatment ID> | <status> | <materiality> | <gate effect>; "
        "<validation ID> | <status> | <materiality> | <gate effect>]"
    )
    assert pair_shape in operational_core
    assert pair_shape in operational_reference
    assert (
        pair_shape.replace("<treatment ID>", "<treatment OR ID>").replace(
            "<validation ID>", "<validation OR ID>"
        )
        in operational_asset
    )
    for surface in (
        "recovery",
        "dependency",
        "required-revisions",
        "evidence",
        "decisions",
        "unknowns",
        "residual-risk",
        "result-summary",
        "handoff",
    ):
        assert surface in operational_core
        assert surface in operational_reference
        assert surface in operational_asset
    for field in (
        "Applicable predicate-pair state ledger entry, copied verbatim from the canonical ledger below",
        "Applicable full predicate-pair state ledger entry, copied verbatim for this section",
        "Applicable full predicate-pair state ledger entry, copied verbatim for this evidence surface",
        "Applicable full predicate-pair state ledger entry, copied verbatim",
    ):
        assert field in operational_asset


def test_release_remediation_assets_preserve_status_and_finding_lifecycle() -> None:
    from importlib import resources

    library = resources.files("agent_workflows").joinpath("library")
    threat_report = library.joinpath("assets", "security", "threat-model-template.md").read_text(
        encoding="utf-8"
    )

    assert "MF / NH / Q" in threat_report
    assert "Open or resolved disposition" in threat_report
    assert "Current-head evidence" in threat_report

    template_paths = (
        ("assets", "platform", "feasibility-assessment-template.md"),
        ("assets", "product", "build-brief-template.md"),
        ("assets", "product", "product-specification-template.md"),
        ("assets", "quality", "design-architecture-matrix-template.md"),
        ("assets", "quality", "qa-report-template.md"),
        ("assets", "quality", "review-report-template.md"),
        ("assets", "security", "threat-model-template.md"),
    )
    for path in template_paths:
        assert "Calibration excerpt" not in library.joinpath(*path).read_text(encoding="utf-8"), (
            path
        )


def test_principal_codebase_reviewer_assesses_intent_and_determinism() -> None:
    reviewer = find_item("agents", "principal-codebase-reviewer")

    assert reviewer.relative_path == "quality/principal-codebase-reviewer.md"
    assert "intended-versus-actual behavior matrix" in reviewer.body
    assert "deterministic systems" in reviewer.body
    assert (
        "MF/NH/Q lifecycle, evidence-backed impact priority, and remediation phase" in reviewer.body
    )
    assert "Do not implement fixes" in reviewer.body


def test_project_workflow_rejects_reserved_skill_ids(tmp_path: Path) -> None:
    workflow = tmp_path / ".172x/workflows/invalid.md"
    workflow.parent.mkdir(parents=True)
    workflow.write_text(
        """---
id: workflow-composer
name: Invalid Workflow
description: Invalid project workflow.
version: 1
---
## Purpose
Invalid.
## Inputs
Task.
## Participating agents
- `missing-agent`
## Flow
1. Invalid.
## Parallel work
None.
## Feedback loops
None.
## Human gates
Human decides.
## Completion criteria
Never.
## Failure and escalation
Stop.
""",
        encoding="utf-8",
    )

    with pytest.raises(LibraryError, match="reserved 172X skill"):
        load_workflows(tmp_path)


def test_project_workflow_rejects_unknown_agents(tmp_path: Path) -> None:
    workflow = tmp_path / ".172x/workflows/invalid.md"
    workflow.parent.mkdir(parents=True)
    workflow.write_text(
        """---
id: invalid-workflow
name: Invalid Workflow
description: Invalid project workflow.
version: 1
---
## Purpose
Invalid.
## Inputs
Task.
## Participating agents
- `missing-agent`
## Flow
1. Invalid.
## Parallel work
None.
## Feedback loops
None.
## Human gates
Human decides.
## Completion criteria
Never.
## Failure and escalation
Stop.
""",
        encoding="utf-8",
    )

    with pytest.raises(LibraryError, match="unknown participating agents: missing-agent"):
        load_workflows(tmp_path)


@pytest.mark.parametrize(
    "frontmatter",
    [
        "id: qa\nname: QA\ndescription: Test\nversion: 1\nextra: no",  # unknown key
        "id: qa\nid: another\nname: QA\ndescription: Test\nversion: 1",  # duplicate
        "id: QA\nname: QA\ndescription: Test\nversion: 1",  # invalid ID
        "id: qa\nname: QA\ndescription: Test\nversion: 0",  # invalid version
        "id: qa\nname: QA\ndescription: [not a scalar]\nversion: 1",  # list syntax
    ],
)
def test_parser_rejects_invalid_flat_frontmatter(tmp_path: Path, frontmatter: str) -> None:
    path = tmp_path / "bad.md"
    path.write_text(f"---\n{frontmatter}\n---\nbody\n", encoding="utf-8")

    with pytest.raises(LibraryError, match="bad.md"):
        parse_markdown(path)


def test_parser_requires_closing_delimiter(tmp_path: Path) -> None:
    path = tmp_path / "bad.md"
    path.write_text("---\nid: qa\nname: QA\ndescription: Test\nversion: 1\n", encoding="utf-8")

    with pytest.raises(LibraryError, match="bad.md"):
        parse_markdown(path)


def test_parser_returns_frontmatter_and_body(tmp_path: Path) -> None:
    path = tmp_path / "qa.md"
    path.write_text(
        "---\nid: qa\nname: QA Agent\ndescription: Verifies behavior.\nversion: 1\n---\n## Mission\nTest\n",
        encoding="utf-8",
    )

    item = parse_markdown(path)

    assert item.id == "qa"
    assert item.version == 1
    assert item.body == "## Mission\nTest\n"
