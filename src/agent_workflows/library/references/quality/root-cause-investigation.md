# Root-cause investigation

Use this reference when diagnosing a defect whose mechanism is unclear, intermittent, or crosses
module or service boundaries. Apply it proportionately: a deterministic local exception needs a
tight reproduction and trace; a flaky concurrency or production failure needs disciplined
hypothesis elimination.

## Required inputs

- Failure symptom, exact logs, stack trace, or failing assertion.
- Identified artifact, commit, release version, and execution environment.
- Authoritative expected behavior (specification, contract, or prior passing baseline).
- Recent change window or deployment context when available.
- Safe read-only and local reproduction boundaries (no live production mutation).

An unidentified artifact or unavailable reproduction environment does not forbid read-only
evidence gathering, but it blocks claiming a confirmed root cause when runtime state is decisive.

## Staged method

1. **Preserve the original failure.** Record exact error text, exit code, timestamps, seed/locale,
   and artifact identity before altering any local state.
2. **Isolate the smallest reproducer.** Shrink inputs, concurrency, or call depth until removing
   any remaining step makes the failure disappear.
3. **Differentiate symptom from cause.** Trace backwards from the crash or wrong output to the
   first invariant violation rather than stopping at the final stack frame.
4. **Enumerate competing hypotheses.** Write at least two falsifiable explanations (for example:
   state ordering, stale cache, boundary parsing, environment drift, or dependency regression).
5. **Run discriminating checks.** Choose the smallest read-only inspection, targeted log, git bisect
   step, or isolated test that separates the hypotheses. Record both disproved and supported paths.
6. **Confirm causality.** Verify that the proposed cause predicts both the observed failure and at
   least one boundary condition (such as why unaffected inputs still pass).
7. **Define the handoff contract.** State the minimal failing check and exact pass condition for
   the implementing engineer without dictating unrelated refactors.

## Hypothesis matrix

| Hypothesis | Predicted observation if true | Check or inspection run | Result (`supported`, `disproved`, `untested`) | Evidence |
| --- | --- | --- | --- | --- |
| | | | | |

## Normal and failure paths

On the normal path, a deterministic local reproduction exposes the first broken invariant, competing
hypotheses are disproved with observed output, and the implementing engineer receives a minimal
failing test case plus exact pass condition.

On an intermittent or non-reproducible path, record every failure rate, environment variable,
ordering dependency, and missing signal. Propose the smallest safe observability or fixture step
needed to confirm causality instead of guessing. If a security vulnerability or active data
corruption is discovered during diagnosis, escalate immediately rather than continuing silently.

## Common mistakes

- Editing production code before reproducing the failure.
- Treating the first plausible explanation as confirmed without testing alternatives.
- Fixing a downstream symptom (such as catching an exception) while leaving the broken invariant.
- Rerunning a flaky test until it passes and discarding the failing trace.
- Conflating a correlated deployment or dependency bump with proof of causation.
- Combining root-cause diagnosis, implementation, and self-QA into one unreviewed pass.

## Calibration

**Good:** “`POST /invoices` returned 500 only when `discount_bps=0`. Disproved serialization drift
(payload matched schema); observed `divide_by_zero` in `pricing.py:84` when `discount_bps` is falsy
and falls back to `None`. Minimal failing test reproduces 100% on commit `a91b2c`.”

**Counterexample:** “Added a null check in the controller and the endpoint returned 200 once.”

## Evidence expectations

Cite exact commands, seeds, environment versions, file paths, line numbers, and observed output on
the identified artifact. Distinguish direct observations from inferred mechanisms and open unknowns.

## Escalation triggers

- Expected behavior conflicts across specifications or callers (human or `principal-architect`).
- Diagnosis uncovers an authorization bypass, secret exposure, or injection flaw (`security-reviewer`).
- Safe reproduction requires production data or live state outside approved read-only boundaries
  (human decision owner).

## Related assets

- `assets/quality/root-cause-report-template.md`
- `references/common/evidence-and-uncertainty.md`
- `references/common/handoff-envelope.md`
