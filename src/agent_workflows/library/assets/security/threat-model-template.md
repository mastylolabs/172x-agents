# Security threat model and change-risk review: <change>

## Result

`APPROVED` | `CHANGES_REQUESTED`

- Reviewed artifact, diff, or head:
- Request and acceptance criteria:
- QA evidence version:
- Review scope and explicit exclusions:
- Verdict rationale and evidence limit:

This verdict is bounded to the reviewed artifact and evidence. It is not a security guarantee or an
external provider approval.

## Assets and data

| Asset or data | Sensitivity source | Owner | Required property | Retention or exposure concern |
| --- | --- | --- | --- | --- |
| | | | | |

## Actors, entry points, and trust boundaries

| Actor or dependency | Capability or trust level | Entry point/data flow | Boundary crossed | Evidence |
| --- | --- | --- | --- | --- |
| | | | | |

## Abuse cases and controls

### THREAT-<number>: <abuse case>

- Attacker or failure actor and preconditions:
- Asset and trust boundary:
- Abuse path:
- Existing preventive, detective, and recovery controls:
- Direct observation or reproduction:
- Exploitability and impact rationale:
- Classification: confirmed vulnerability | material risk | hardening opportunity | unknown
- Finding lifecycle: MF | NH | Q
- Lifecycle state: open | resolved | declined with accepted rationale | answered with evidence
- Blocking effect on verdict or criterion:
- Required mitigation and owner:
- Retest or pass condition:
- Current-head disposition evidence and refreshed QA/security evidence:
- Residual risk:

Cover only activated authentication, authorization, validation, injection, secrets, dependency,
logging, privacy, availability, unsafe-default, and recovery paths.

## Finding lifecycle

| Finding ID | Security classification | MF / NH / Q | Open or resolved disposition | Blocking effect | Current-head evidence | Owner and next action |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

Preserve specialist classification and translate its unresolved effect into the shared lifecycle.
An MF closes only after the changed artifact and affected QA/security evidence are current. An NH
decline requires an evidence-backed rationale accepted by the independent reviewer. A material Q
requires an evidenced answer or authorized decision.

## Evidence and uncertainty ledger

### Facts

- Authoritative policy, classification, contract, or requirement:

### Observations

- Code, data flow, configuration, dependency, command, or behavior directly inspected:

### Inferences

- Risk conclusion, supporting observations, and reasoning link:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Review classification or mitigation disposition and rationale:

### Unknowns

- Unreviewed surface or missing evidence, consequence, and next resolver:

## Residual-risk register

| Risk | Evidence state | Impact | Accepted or proposed treatment | Authorized owner |
| --- | --- | --- | --- | --- |
| | | | | |

## Handoff envelope

- Receiver and requested action:
- Threat-model artifact and reviewed version:
- Acceptance-criteria status:
- Evidence state and coverage limits:
- Assumptions:
- Unresolved security, policy, or architecture decisions:
- Residual risks:
- External-action state:
