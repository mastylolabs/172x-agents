# Preimplementation threat and control modeling

Use this reference when authoritative product behavior and stable architecture activate a material trust boundary,
sensitive data flow, identity or authorization decision, untrusted input, privileged action,
external dependency, secret, abuse path, or availability concern before implementation. The output
is a design contract, not proof that any control exists and not a postimplementation security
verdict.

## Required inputs

- Identified authoritative brief with `BR/AC` IDs or authoritative specification with `REQ/AC` IDs,
  each with explicit pre-build gate state, plus acceptance criteria, non-goals, and source authority.
- Authoritative data classification where a source assigns it to exact named elements, plus
  ownership, purpose, retention, deletion, privacy, and security requirements for activated paths.
- Versioned architecture with actors, identities, entry points, components, data flows, storage,
  dependencies, trust boundaries, privileged operations, and normal/failure behavior.
- Deployment assumptions with their source and recorded authority state, separately authorized
  security decisions, and known constraints.
- Intended implementation, QA, security-review, operational-review, and human decision owners.

Missing or conflicting authority for an activated classification, permitted behavior,
authorization, retention, or trust boundary blocks a ready contract. An unclassified related or
derived element remains `UNKNOWN` when no supplied source activates its classification; that alone
does not block the contract. A reversible modeling assumption may proceed only when it cannot
establish policy, targets, attacker capability, control existence, or risk acceptance.

## Readiness test

Before enumerating threats, record each source and version and answer:

1. What behavior and data flows are authoritative at their recorded gate state, and what is
   explicitly outside scope?
2. Who owns each asset, identity decision, exact source-classified data element, and trust boundary?
3. Which security properties come from authoritative policy or criteria?
4. Which architecture decisions are fixed, and which remain unresolved?
5. Which human owns scope, policy, and residual-risk decisions?

If an answer changes product behavior, data authority, or system boundaries, return the gap to its
owner. Threat modeling may expose a missing decision; it does not gain authority to make it.

## Staged method

1. **Freeze scope and authority.** Identify source versions, authority order, consumers, non-goals,
   and evidence limits. Preserve contradictions instead of blending them.
2. **Map assets and properties without propagating classification.** Apply a classification only to
   the exact data elements named by its authoritative source. Related or derived status, scan
   verdicts, job metadata, identifiers, indexes, logs, and control results remain classification
   `UNKNOWN` unless a source explicitly classifies them. Never cite a source as evidence for a class
   it does not state. An unknown class does not erase supplied integrity, authorization,
   minimization, logging, or linkage-risk controls. Record each authoritative property, its exact
   subject, owner, and required confidentiality, integrity, availability, privacy, retention,
   deletion, encryption, or audit behavior.
3. **Map actors and capabilities.** Include users, administrators, services, jobs, providers, and
   failure actors. Distinguish supplied capability from speculation.
4. **Trace flows and trust transitions.** Follow input, identity, authorization context, data,
   metadata, secrets, logs, callbacks, storage, and deletion across owning boundaries. Include
   normal, denied, degraded, retry, timeout, partial-failure, and recovery paths when activated.
5. **Enumerate plausible abuse and failure paths.** Start from a supplied actor capability or
   component failure, name the precondition, boundary, action sequence, affected asset, and impact
   source. Do not use a generic taxonomy as the conclusion.
6. **Define control requirements.** Give each material requirement a stable `CTRL-*` identifier,
   link it to one or more threats and authoritative sources/gate states, name the owning boundary and delivery owner,
   state safe-failure behavior, and distinguish preventive, detective, and recovery intent.
7. **Check activated-property coverage.** Map every material property in the source inventory to at
   least one complete `CTRL-*` entry. Retention/deletion, encryption at rest or in transit, and
   scanner or dependency timeout/failure behavior require traceable coverage when supplied; leaving
   a property only in an asset table, residual unknown, or handoff is incomplete.
8. **Define lifecycle evidence in gate order.** Preserve this invariant: design-architecture
   compatibility review → human build decision → if authorized, implementation → independent
   QA and postimplementation security evidence. Specify what each stage must establish and what
   `operational-readiness-reviewer` must verify only when operational risk is material. In a
   READY_FOR_REVIEW preimplementation contract, absent implementation, QA, and postimplementation
   security evidence is an expected lifecycle evidence limit, never a defect or prerequisite for
   the human build decision.
9. **Disposition uncertainty.** Mark each threat as covered by a specified control, unresolved,
   outside authoritative scope, or requiring an authorized decision. Proposed treatment is not accepted
   risk.
10. **Issue the contract state.** Use `assets/security/threat-control-contract-template.md` and
    return READY_FOR_REVIEW only when every activated material property has complete control
    coverage and every material threat is traceable to an owned, testable control or an actually
    evidenced authorized decision. A pending decision request cannot support READY_FOR_REVIEW. Use
    REVISE for a correctable source, architecture, or contract gap an existing owner can resolve;
    use BLOCKED only when supplied facts establish a material authority conflict or unresolved
    human-only decision.

## Selection rules

| Surface | Activate when | Required analysis |
| --- | --- | --- |
| Identity and authentication | Identity establishment, credentials, tokens, sessions, recovery, or service identity changes | Issuer and verifier, lifecycle, replay/revocation, failure, and logging boundaries from the authoritative source and gate state |
| Authorization and tenancy | Access depends on role, ownership, tenant, relationship, state, or privileged action | Policy source, owning enforcement boundary, allowed/denied flows, confused-deputy paths, and safe default |
| Untrusted input and output | External data reaches parsing, queries, commands, templates, files, URLs, models, or downstream systems | Canonicalization, bounds, validation owner, output handling, injection/confusion paths, and failure behavior |
| Sensitive data and privacy | Personal, regulated, confidential, credential, or business-sensitive data is collected, stored, moved, derived, logged, or deleted | Exact element-to-classification source mapping or `UNKNOWN`; minimization, purpose, access, disclosure, retention/deletion, encryption context, linkage risk, and owner without class propagation |
| Secrets and cryptographic material | Keys, tokens, credentials, signing, encryption, rotation, or configuration secrets are present | Source and access boundary, lifecycle, revocation, failure, exposure, and evidence without secret values |
| Dependencies and callbacks | A package, image, plugin, service, webhook, callback, queue, build input, or provider crosses ownership | Provenance/identity, authentication, integrity, replay, timeout, isolation, privileges, failure, and recovery |
| Logging and detection | Sensitive context or a security-significant event may be recorded | Required event, correlation, redaction, access, retention, signal owner, investigation path, and failure visibility |
| Availability and abuse | Expensive, repeatable, asynchronous, shared, quota-bound, or critical work is exposed | Authoritative limits at their recorded gate or authority state, if any; cancellation, backpressure, idempotency, isolation, detection, degradation, and recovery |
| Deployment and unsafe defaults | First-run, missing configuration, migration, fallback, or recovery changes trust behavior | Deny/safe default, compatibility, operator visibility, recovery, and authorization of exceptional modes |

Do not activate a category merely to fill a template. Conversely, do not omit a real boundary
because no preferred taxonomy label fits it.

## Control-requirement rules

A usable `CTRL-*` requirement includes:

- linked threat and authoritative product, data, policy, or architecture source;
- owning enforcement boundary and responsible delivery owner;
- observable control intent without prematurely selecting implementation detail;
- preventive, detective, and recovery behavior where each is material;
- safe behavior for missing identity, invalid input, dependency failure, timeout, retry, and partial
  completion where activated;
- design-review reconciliation and implementation evidence;
- independent negative, boundary, or recovery check and pass condition;
- residual uncertainty and authorized decision owner.

Before issuing READY_FOR_REVIEW, perform a bidirectional trace: every `CTRL-*` points to an
authoritative property, and every activated material property points to at least one complete
`CTRL-*`. This includes supplied retention/deletion and encryption requirements even when another
control already addresses the same asset or threat.

Prefer a technology-neutral control when multiple implementations can satisfy the authoritative
property. Name a concrete mechanism only when the architecture or policy already selects it or when
the mechanism itself is part of the required contract. Never turn a remembered best practice into
new policy.

## Normal and failure paths

On the normal path, authoritative sources agree, every material flow and trust transition is
identified, threats are specific, controls are owned and observable, lifecycle evidence is defined,
and design-architecture review receives one versioned contract.

The lifecycle remains design-architecture compatibility review → human build decision → if
authorized, implementation → independent QA and postimplementation security evidence. A
READY_FOR_REVIEW contract therefore records missing implementation and later verification evidence
as expected preimplementation limits. Neither that absence nor a downstream evidence obligation may
be described in a risk or gate-effect row as blocking the human build decision.

If supplied sources conflict or a material residual-risk/product decision genuinely needs
human-only authority, issue BLOCKED with the competing or missing authority and smallest human
decision. If a correctable
architecture gap coexists, send `principal-architect` a separate boundary/owner request and pass
condition; do not downgrade the overall state to REVISE or combine the receivers ambiguously. If
architecture alone omits a boundary, queue identity/authorization/integrity/replay contract,
retry/recovery behavior, or owner that existing architecture and engineering roles can supply,
issue REVISE to `principal-architect`. Do not promote unspecified, non-activated generic fields into
human decision requests. If a threat is
plausible but impact or control authority is unavailable, preserve it as an unknown and withhold
READY_FOR_REVIEW. If a later source changes, version the contract and invalidate affected threats,
controls, and downstream evidence.

## Common mistakes

- Copying a generic threat checklist without tracing actors, assets, boundaries, and authoritative flows.
- Treating a proposed control, test, scanner, alert, or runbook as implemented evidence.
- Inventing data classification, compliance scope, attacker capability, numeric limits, or risk
  appetite.
- Propagating a classification from named content to related or derived status, verdict, job
  metadata, identifiers, indexes, logs, or control results, or citing a source that never assigns
  that class.
- Leaving an activated retention, deletion, or encryption property outside the complete `CTRL-*`
  register because it appears in an asset table, unknown, risk, or handoff.
- Choosing a vendor, library, protocol, or architecture that an authoritative source did not select.
- Using client-side behavior as the owning control for server-side authorization.
- Assigning every threat to “engineering” without a concrete boundary and accountable owner.
- Calling a risk accepted because a mitigation is planned or a deadline is near.
- Declaring the system secure because modeled threats have controls on paper.

## Calibration

**Good:** “Architecture v7 accepts a provider callback across Boundary B-3. Policy v2 requires
authenticated service input and tenant isolation. THREAT-5 is callback replay into another tenant.
CTRL-6 requires provider identity verification, tenant binding at the service boundary, replay-safe
state transition, and denied/replay QA cases. The exact signing mechanism remains an architecture
decision.”

**Counterexample:** “Use HMAC webhooks, a WAF, and zero-trust networking.” No supplied source selects
those mechanisms, and the statement has no actor, asset, path, owner, or observable pass condition.

## Evidence expectations

Use `references/common/evidence-and-uncertainty.md` to distinguish authoritative facts, inspected
architecture observations, threat inference, modeling assumptions, decisions within role, and
unknowns. Cite source version, gate state, location, and exact named subject for every authoritative
classification or property; never cite a classification source for an element it does not classify.
A threat is supported by a specific actor/precondition/path and an authoritative impact source; a control is supported by the
property it must enforce, not by familiarity or popularity.

## Escalation triggers

Escalate conflicting policy or classification; authority that is missing for an activated property;
unresolved product behavior; a control that changes an authoritative contract; material
privacy, legal, compliance, safety, or risk-acceptance questions; suspected active compromise;
unavailable authority for a high-impact path; or a request to implement, approve, or claim a
control or external action. Route correctable architecture identity, authorization, integrity,
replay, retry, recovery, and boundary-ownership gaps to `principal-architect` as REVISE when no
human-only authority conflict is supplied.

## Related assets

- `assets/security/threat-control-contract-template.md` for the versioned preimplementation
  contract.
- `references/common/evidence-and-uncertainty.md` for source and uncertainty separation.
- `references/common/handoff-envelope.md` for design review and human-gate transfer.
