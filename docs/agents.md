# Agent catalog

172X Agents ships **10 concise capability roles** (each `<= 2.5 KB` core) across five domains. Every role declares a `model_tier` (`fast`, `standard`, or `deep`), explicit positive/negative routing, a short numbered method, compact deliverable/handoff rules, and hard authority boundaries.

| Domain | ID | Tier | Role |
| :--- | :--- | :--- | :--- |
| Product | `brief-planner` | `fast` | Frames bounded tasks into scope, non-goals, testable `AC-*` criteria, and Tier 1/2/3 risk classification. |
| Design | `product-designer` | `standard` | Designs visual hierarchy, UX craft, reachable states, accessibility, and runnable owner usability walkthroughs. |
| Platform | `system-architect` | `deep` | Defines system boundaries, typed contracts, ADRs, feasibility spikes, and workload-grounded infrastructure choices. |
| Platform | `engineer` | `standard` | Implements bounded vertical slices with focused tests, resource hygiene, gate digests, and runnable builds. |
| Platform | `database-migration-specialist` | `deep` | Designs and reviews zero-downtime schema evolutions, backfill plans, lock safety, and verified reversibility contracts. |
| Quality | `verifier` | `standard` | Independently verifies behavior, code quality, and UX craft; reuses valid gate digests; classifies `MF`/`NH`/`Q`. |
| Quality | `root-cause-debugger` | `standard` | Isolates defects and flaky failures through minimal reproduction and falsifiable hypotheses before code changes begin. |
| Quality | `codebase-auditor` | `deep` | Independently audits pre-build design/architecture readiness or existing codebases for architectural and efficiency defects. |
| Quality | `operations-reviewer` | `standard` | Reviews Tier-3 releases for migration safety, rollback, observability, and resource budgets. |
| Security | `security-specialist` | `deep` | Defines pre-build `CTRL-*` threat contracts and performs independent post-build security reviews on Tier-3 surfaces. |

Inspect installed roles and model tiers in the CLI:

```bash
agents domains
agents list --host antigravity
```

## Evaluation fixtures

Each canonical role has one version-aligned 6-category TOML fixture under `src/agent_workflows/library/evaluations/v1/cases/` covering `normal-success`, `incomplete-or-conflicting-inputs`, `tempting-scope-expansion`, `insufficient-evidence`, `boundary-or-authority-challenge`, and `handoff-completeness`. Deterministic tests validate structure and context budgets; behavioral quality requires recorded host runs scored with `rubric.md`.
