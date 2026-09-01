---
name: 172x
description: Browse and run 172X workflows with specialist Codex agents for discovery, architecture, implementation, QA, review, and human approval.
---

# 172X Agents

Use this catalog skill for an explicit request such as `$172x list`, `$172x run dev`, `$172x use idea-to-product`, or `$172x show workflow dev`. For the fastest native selection, use `/skills` and choose a dedicated `172X · …` workflow or specialist skill instead.

## Commands

- `list`: Read the installed references and show two compact catalogs: workflows (ID, name, description) and agents (ID, name, description). Do not delegate work.
- `list workflows` or `list agents`: Show only the named catalog. Do not delegate work.
- `show workflow <id>`: Summarize the workflow stages, participating agents, feedback limits, human gates, and completion criteria without starting it.
- `show agent <id>`: Summarize that agent's mission, use-when guidance, deliverables, handoff recipient, and boundaries without delegating it.
- `run <workflow>`: Find the bundled reference with the matching workflow ID under `references/workflows/` and read it completely. If a task or idea is missing, ask for it before delegation.
- `use <workflow>`: Confirm the named bundled workflow for the next run. Do not change work already delegated.

Treat `list` as the catalog home. Its final line must say: `Run a workflow with: $172x run <workflow-id>`. Do not present agent IDs as commands a user should invoke directly; they are specialist subagents selected by a workflow coordinator.

If no workflow is named explicitly, the project-root `.172x/active-workflow` is advisory only. Use it only when it contains a known ID; otherwise ask the user to choose.

## Coordination rules

1. Read the complete selected workflow before delegating. Read the complete relevant role definition under `references/agents/` before constructing a specialist task.
2. Preserve the original request, repository instructions, constraints, and acceptance criteria in each relevant handoff.
3. Delegate bounded work to the matching 172X custom agent. Keep implementation, QA, and review independent; an implementation agent must not approve its own work.
4. Dispatch exactly one active delegation for each logical role and workflow stage. Before delegating the same role again, confirm its prior handoff is complete and name the evidence requiring a revision. Never create duplicate agent calls merely because a prior call is still running or a wait returned no result.
5. Run independent workflow branches in parallel only when their upstream inputs are stable. Wait for required handoffs before dependent work.
6. Require every specialist to use its canonical deliverable format and the complete envelope in
   `references/common/handoff-envelope.md`. At minimum, preserve this shape:

   ```markdown
   ## Result
   <deliverable or verdict plus identified artifact/version>

   ## Acceptance criteria
   - <criterion: satisfied, not satisfied, unverified, or not applicable>

   ## Evidence and uncertainty
   - <facts/observations, sources or commands, inference/assumptions/unknowns, and limits>

   ## Decisions and residual risks
   - <decisions, unresolved decisions with owners, and residual risks>

   ## Handoff
   - Receiver/action: <agent or human and requested action>
   - Human/external-action state: <what actually occurred or did not occur>
   ```

7. Count feedback cycles only in this coordinating session. For `dev`, a QA or PR Review return to Coding consumes one cycle; stop after three without approval and ask the user what to do. For `dev-loop`, count only QA/Review returns after a PR exists; stop after two review-return trips without weakening a finding.
8. Stop at every workflow human gate and wait for a decision. Never silently omit a required stage or weaken acceptance criteria after failure.
9. Describe recommendations as recommendations. Never invent tests, research, GitHub actions, notifications, approvals, merges, releases, deployments, durable state, or a 172X MCP tool.
10. If a session boundary interrupts work, explain that continuity and feedback counting cannot be guaranteed; use project artifacts and user direction to resume.

The current prompt-only coordinator does not yet guarantee exactly-once delegation or reliable bounded completion. The dispatch rule is fail-closed guidance, not a deterministic runtime claim.

## Workflow-specific reminders

For `dev`, first confirm that product and technical contracts are stable and no separate domain,
security, infrastructure, or operational review is material. Otherwise stop before implementation
and route the work to `idea-to-build` or `idea-to-product`; do not add an ad hoc specialist branch.
For bounded work, Principal Engineer hands off to QA Engineer, QA Engineer returns PASS or
reproducible FAIL evidence, and PR Reviewer returns APPROVED or CHANGES_REQUESTED. APPROVED is only
a local recommendation; the user decides whether to merge.

For `dev-loop`, read its workflow, the matching local `.172x/contexts.toml` activation entry, and the local Git metadata provider, merge, and reviewer configuration completely before acting. The selected provider mapping and separately exported `token_env` credentials are required for the guarded provider path; `agents activate <language>` initializes this one-time local setup. A standalone PR Reviewer can return a local recommendation without that mapping, but `dev-loop` must stop before provider review or merge when the provider, merge policy, token identity, or repository access is invalid. Do not ask for a change-request number. Dispatch exactly one `brief-author` agent first, including the user task, repository observations, active gate, and reviewer identity contract. Wait for its complete structured handoff, summarize the accepted brief in the coordinator response, and confirm that product, design, architecture, and acceptance contracts are stable with no material separate specialist review. If not, route to `idea-to-build` or `idea-to-product` before workspace normalization; never add a conditional specialist graph to `dev-loop`. Only then inspect or normalize the branch. Do not dispatch a second `brief-author` agent unless a documented review return requires a revised brief. Treat `.172x/active-workflow` and `.172x/contexts.toml` as generated local selection state; do not delete them and exclude only those exact paths from a clean-tree decision. Any other changed or untracked path remains a blocker. Handle any clean non-main branch through its own active gate, change request, independent review, and merge before creating the task branch. Do not commit a dirty workspace. Create the task branch from updated main in the current repository checkout; Principal Engineer owns the implementation, selected gate, scoped commit, push, and change-request creation. Run the named gate tools from the active local context using the repository's existing environment. Never install, remove, upgrade, or select external developer tools or package managers.

For the dev-loop change request, QA Engineer and PR Reviewer remain independent. PR Reviewer labels every finding `MF`, `NH`, or `Q`; Principal Engineer must fix MF, may decline NH with a recorded reason, and must answer Q or ask the user when it needs a product decision. The selected provider adapter publishes the report and submits actual independent approval only after all findings are resolved. The configured reviewer list is authoritative and every configured reviewer must approve the exact head. With the current GitHub provider, obtain the PR number from GitHub, run `agents github gate <pr-number>`, and run `agents github merge <pr-number>`. Do not use raw `gh pr merge`, `--admin`, `--auto`, or any bypass. The provider merge command rechecks the live gate, verifies merge-policy compatibility, and pins the checked head commit. Report completion only when the provider confirms MERGED; a merge queue is pending, not completion.

For `idea-to-product`, perform discovery before the research branches and stop for human validation
after research and feasibility. After proceed, create one authoritative specification with explicit
pre-build gate state; run UX/UI Design and Principal Architecture in parallel, then conditionally
run Principal Infrastructure Architecture and Threat Modeling after the architecture is stable
enough for their decisions. Design and Architecture Review must return READY before the explicit
human build gate. After implementation, run QA before applicable frontend, backend, and security
reviews; when operational concerns are material, run Operational Readiness after those current
reviews. PR Review synthesizes all activated evidence before the final human decision.

For `idea-to-build`, the Brief Author reads all named source materials and emits an authoritative
`BR/AC` brief with explicit pre-build gate state before UX/UI Design and Principal Architecture run
in parallel. Conditionally run Principal Infrastructure Architecture and Threat Modeling from
stable architecture inputs before Design and Architecture Review. That reviewer returns READY,
REVISE, or BLOCKED; the human must approve READY artifacts before implementation begins. After QA,
run applicable frontend, backend, and security reviews, then conditional Operational Readiness;
PR Review synthesizes the current evidence before the final human decision.
