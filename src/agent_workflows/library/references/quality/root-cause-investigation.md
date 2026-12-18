# Root-Cause Investigation Reference

Apply this reference when diagnosing unclear, intermittent, or cross-boundary failures.

## Staged investigation

1. **Preserve the failure:** Capture exact error text, exit code, commit SHA, runtime versions, and seed/locale before modifying anything.
2. **Minimize reproduction:** Shrink inputs, concurrency, or call depth until removing any remaining step eliminates the failure.
3. **Trace to the first broken invariant:** Work backward from the final symptom or stack frame to the state transition that first violated the contract.
4. **Test competing hypotheses:** Write >= 2 falsifiable hypotheses with a discriminating check for each; record both disproved and supported paths.
5. **Confirm causality:** Verify the mechanism predicts both the failing case and why unaffected cases continue to pass.

## Flaky & non-reproducible discipline

- Never rerun an intermittent failure until green and discard the failing trace.
- Probe ordering, concurrency, time/locale sensitivity, cache/state bleed, and environment drift.
- When reproduction is blocked by unavailable production telemetry, return `INCONCLUSIVE` with ranked hypotheses and the smallest safe diagnostic probe needed.

## Escalation rules

- Expected behavior conflicts across callers or specs → route to `system-architect` or human owner.
- Investigation uncovers authorization bypass, secret leak, or injection → escalate to `security-specialist`.
- Reproduction requires live production state outside read-only boundaries → stop for human approval.
