# Threat and Control Contract: <scope>

## Contract state

`READY_FOR_REVIEW` | `REVISE` | `BLOCKED`

- Contract ID and version:
- Authoritative brief (`BR/AC`) or specification (`REQ/AC`), version, and explicit pre-build gate state:
- Architecture and decision versions:
- Policy, classification, and constraint sources:
- Scope and non-goals:
- Intended design-review and human build-gate owners:
- State rationale and evidence limit:

This preimplementation contract specifies required controls and evidence. It does not claim that a
control is implemented, that design is approved, that risk is accepted, or that a human/external
gate occurred.

Preserve this lifecycle invariant: design-architecture compatibility review → human build decision
→ if authorized, implementation → independent QA and postimplementation security evidence. In
`READY_FOR_REVIEW`, missing implementation, QA, and postimplementation security evidence is an
expected lifecycle evidence limit, never a defect or prerequisite for the human build decision.

## Authority and readiness

| Source and version | Authority and activated requirement | Conflict or gap | Owner and required resolution |
| --- | --- | --- | --- |
| | | | |

## Assets and required properties

Classifications are source-bound to exact named elements. Record `UNKNOWN` for every related or
derived element that no authoritative source explicitly classifies; never propagate a class through
linkage or cite a source that does not state it. Continue to record supplied integrity,
authorization, minimization, logging, and linkage-risk properties without inventing a class.

| Asset or exact data element | Classification and exact source scope, or `UNKNOWN` | Owner | Required confidentiality, integrity, availability, privacy, minimization, retention, deletion, encryption, or audit property |
| --- | --- | --- | --- |
| | | | |

## Activated-property coverage

Every material security or privacy property activated by a supplied source must map to a complete
control entry. Include retention/deletion and encryption at rest or in transit when supplied; an
asset row, residual unknown, or handoff mention is not control coverage.

| Authoritative property, source, gate state, and exact subject | Required `CTRL-*` entries | Coverage state or gap | Owner and owning boundary |
| --- | --- | --- | --- |
| | | | |

## Actors, entry points, and dependencies

| Actor, service, or failure source | Supplied capability or trust | Entry point/dependency | Owned boundary | Evidence or assumption |
| --- | --- | --- | --- | --- |
| | | | | |

## Data flows and trust boundaries

| Flow/boundary ID | Source to destination | Data, identity, and authorization context | Normal and material failure behavior | Source and unresolved gap |
| --- | --- | --- | --- | --- |
| | | | | |

## Threat register

### THREAT-<number>: <specific abuse or failure path>

- Actor or failure source and preconditions:
- Asset, flow, and trust boundary:
- Abuse or failure sequence:
- Authoritative impact property, source, and gate state:
- Linked `BR/AC` or `REQ/AC` IDs:
- Required `CTRL-*` entries:
- Evidence and reasoning limit:
- State: control specified | unresolved | outside authoritative scope | authorized decision required
- Owner and next action:
- Residual risk or unknown:

## Control requirements

### CTRL-<number>: <observable control intent>

- Linked threats and authoritative source/gate state:
- Activated properties covered and exact subject:
- Owning enforcement boundary:
- Preventive behavior:
- Detective behavior:
- Recovery and safe-failure behavior:
- Delivery owner:
- Design-review condition:
- Implementation evidence required:
- Independent QA negative/boundary/recovery check and pass condition:
- Postimplementation security-review evidence:
- Operational-readiness evidence when activated:
- Assumptions and unresolved decisions:
- Proposed residual-risk treatment and authorized owner:

## Lifecycle evidence matrix

Record obligations in lifecycle order. For a preimplementation contract, use an explicit
`not yet available — preimplementation` state for downstream evidence that can exist only after the
human authorizes implementation; do not treat that state as a readiness defect.

| Threat/control | Design-architecture review | Implementation evidence | Independent QA | Security review | Operational review | Status/owner |
| --- | --- | --- | --- | --- | --- | --- |
| | | | | | | |

## Acceptance-criteria status

| `BR/AC` or `REQ/AC` ID | Status: satisfied / not satisfied / unverified / not applicable | Contract evidence | Owner and next condition |
| --- | --- | --- | --- |
| | | | |

## Evidence and uncertainty

### Facts

- Authoritative source, version, gate state, location, and property:

### Observations

- Supplied architecture, flow, or artifact directly inspected:

### Inferences

- Threat or control conclusion, support, and reasoning link:

### Assumptions

- Premise, impact if false, and validation owner:

### Decisions

- Modeling or contract decision within role, alternatives, owner, and rationale:

### Unknowns

- Missing authority, flow, evidence, consequence, and next resolver:

## Unresolved decisions and residual risks

`Gate effect` describes the current design-review or human-decision effect, or explicitly names a
later lifecycle gate. It must never say that missing implementation, independent QA, or
postimplementation security evidence blocks build approval; those stages follow an affirmative
human build decision.

| Decision or risk | Evidence state and consequence | Options or proposed treatment | Authorized owner | Gate effect |
| --- | --- | --- | --- | --- |
| | | | | |

## Handoff envelope

- Receiver and requested action:
- Threat and Control Contract ID/version and source versions:
- Acceptance-criteria and `CTRL-*` status:
- Evidence state and coverage limits:
- Assumptions, impact if false, and validation owners:
- Unresolved decisions, options, consequences, and authorized owners:
- Residual risks and mitigation/monitoring owners:
- Human build-gate state:
- External-action state, with identifiers only for actions that actually occurred:
