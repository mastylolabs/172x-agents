# Root-cause investigation report: <defect or failure>

## Status

`CONFIRMED` | `INCONCLUSIVE` | `BLOCKED`

State the artifact path, commit, or release version and environment. `CONFIRMED` requires observed
causal evidence on the identified artifact; competing hypotheses without a discriminating check
remain `INCONCLUSIVE`.

## Symptom and scope

- Artifact identity:
- Environment and relevant versions:
- Expected behavior (with authoritative source):
- Observed failure (verbatim error, exit code, or output):
- Investigation boundaries and coverage limits:

## Minimal reproduction

1. Exact setup and preconditions:
2. Exact command or input sequence:
3. Observed failure output and repeatability rate:

## Hypothesis elimination ledger

| Hypothesis | Discriminating check | Observed outcome | Status (`supported`, `disproved`, `untested`) |
| --- | --- | --- | --- |
| | | | |

## Root cause analysis

- Confirmed causal mechanism (or ranked open hypotheses when `INCONCLUSIVE`):
- First broken invariant (file, symbol, state transition):
- Why unaffected cases continue to pass:

## Evidence and uncertainty ledger

### Facts

- Authoritative contracts, versions, or recorded failure facts:

### Observations

- Directly executed commands, logs, stack traces, and inspected code:

### Inferences

- Causal links drawn from observations and their limits:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Investigation-scoped narrowing or probe decisions:

### Unknowns

- Missing telemetry, unexercised environments, and next resolver:

## Recommended fix scope and pass condition

- Receiving implementation owner (`principal-engineer`, `backend-engineer`, or `frontend-engineer`):
- Minimal fix direction (bounded scope; no speculative refactor):
- Failing regression check that must pass after the fix:
- Out-of-scope follow-ups kept separate:

## Residual risks

- Risk, evidence, impact, and owner:

## Handoff envelope

- Receiver and requested action:
- Artifact and version:
- Acceptance-criteria status:
- Evidence state and coverage limits:
- Assumptions:
- Unresolved decisions and owner:
- Residual risks:
- External-action state:
