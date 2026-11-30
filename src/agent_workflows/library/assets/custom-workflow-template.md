---
id: <kebab-case-workflow-id>
name: <Workflow Name>
description: <One-sentence description of when to run this workflow.>
version: 1
---
## Purpose
<Bounded outcome this workflow delivers.>

## Inputs
<Required task inputs, acceptance criteria, and repository context.>

## Participating agents
- `<agent-id>`

## Flow
1. <Step with named role, model tier hint, and output artifact.>

## Parallel work
<Which independent steps may run in parallel, or why steps stay sequential.>

## Feedback loops
<Bounded return cap (recommended <= 2) and escalation trigger.>

## Human gates
<Explicit owner decisions required before irreversible work or merge.>

## Completion criteria
<Observable evidence required to finish.>

## Failure and escalation
<Exact stop conditions and what to report to the human owner.>
