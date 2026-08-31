# Provider review actions

Use this reference only after the PR Reviewer has a current-artifact verdict and an opted-in
workflow explicitly requires publishing a review or submitting provider approval. A local review
does not require provider configuration, credentials, or network access.

## Required inputs and readiness

- The selected provider and implemented review capability.
- Current change-request identifier and exact reviewed head.
- Versioned local review report, same-head QA PASS, required specialist evidence, and resolved
  finding lifecycle.
- Repository-local reviewer mapping, independently controlled credentials, and explicit workflow
  authority for the requested external action.
- Current change-request state, review threads, feedback limit, and provider gate prerequisites.

Missing provider capability, mapping, credential, independent identity, current-head evidence, or
explicit action authority blocks the external action. It does not block returning the local review
recommendation with an accurate external-action state.

## Staged method

1. Freeze the reviewed head and confirm that the QA report, specialist evidence, findings, and
   review report all identify it.
2. Resolve the selected provider through the implemented capability registry. Do not substitute a
   provider or operation merely because its CLI is installed.
3. Confirm the reviewer identity differs from the implementer and matches the repository-local
   mapping. Never print, persist, or copy a credential into a report.
4. Re-read current provider threads and state. Reopen stale or contradicted findings rather than
   publishing an outdated approval.
5. Publish a non-approving review report only through the selected adapter's guarded operation.
   Record its returned provider identifier and observed result.
6. Submit provider approval only when the workflow authorizes it, QA and every applicable
   specialist review apply to the exact head, all MF/NH/Q items are resolved, and independence is
   preserved.
7. Reconfirm the resulting provider state. Distinguish report acceptance, reviewer approval,
   merge-queue state, and an actual confirmed merge.
8. Preserve the exact external-action result in `assets/quality/review-report-template.md` and
   `references/common/handoff-envelope.md`.

For the current GitHub adapter, local activation stores only reviewer identity mapping in
`.git/172x/config.toml`; token values remain in their named environment variables:

```toml
[github.review]

[[github.review.reviewers]]
login = "172x-reviewer-bot"
token_env = "REVIEWER_GH_TOKEN"
```

The reviewer list is authoritative and has no separate count. The guarded commands are
`agents github reviewer-status`, `agents github review`, and `agents github approve`; use the
documented argument-list interfaces and checked head. Activation, configuration, and command
details remain in `docs/CLI.md`, not in the agent core.

## Selection rules

- Return a local recommendation when no provider action is requested or authorized.
- Publish only through a registered implemented adapter and its narrow review capability.
- Treat every configured reviewer as independently required when the provider workflow says so.
- Never convert a local APPROVED verdict into a provider approval claim.
- Do not approve a changed head with evidence from its predecessor.
- Provider report acceptance is not approval; approval is not merge; merge-queue acceptance is not
  a confirmed merge.

## Normal and failure paths

On the normal path, the reviewed head remains stable, independent credentials are valid, the report
is published, any separately authorized approval is confirmed for that exact head, and the handoff
records provider identifiers without overstating downstream state.

If setup or access is absent, stop the external path and return the local report with the exact
missing prerequisite. If the head changes, findings reopen, threads are unresolved, or the provider
rejects an action, preserve that observation and require refreshed review evidence. Never retry by
weakening identity, branch, review, or protection rules.

## Common mistakes

- Requiring GitHub configuration for a local review.
- Writing a token value into Git metadata, a report, a command transcript, or the repository.
- Treating a role-independent subagent as proof of a distinct provider identity.
- Publishing or approving before all required current-head evidence and findings resolve.
- Resolving a thread from a reply without inspecting the addressed artifact.
- Claiming a provider approval, merge, release, or notification from a local recommendation.

## Calibration

**Good:** “Local verdict APPROVED on head `abc123`. The configured independent GitHub identity was
verified; the report and approval were accepted for that head under the opted-in workflow. Merge
has not occurred.”

**Counterexample:** “The code is approved and merged because the local review passed.” This
collapses local judgment, provider state, and merge confirmation.

## Evidence expectations

Record the exact reviewed head, provider artifact identifier, selected adapter/capability, identity
check, command or provider result, timestamp when material, and coverage limits. Do not expose
credentials. If provider state cannot be inspected, label it unknown rather than inferring it from
local files or prior output.

## Escalation triggers

Escalate missing explicit external-action authority, absent independent identity, provider access
failure, a changed head, unresolved current threads/findings, conflicting provider state, exhausted
feedback limits, or any request to bypass protection or approval requirements.

## Related assets

- `assets/quality/review-report-template.md` for the local verdict and exact external-action state.
- `references/quality/review-findings.md` for finding lifecycle before provider action.
- `references/common/handoff-envelope.md` for the final transfer.
