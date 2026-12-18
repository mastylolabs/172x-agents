# Evidence and Handoff Contract

Apply this contract to every material claim, verdict, and role transition. Keep outputs concise: point to evidence rather than pasting full logs or source files.

## Evidence labels

- **Fact:** Supplied owner direction or verified source record (cite path/version/date).
- **Observation:** Directly inspected file or executed command output (cite command + result).
- **Inference:** Conclusion drawn from facts/observations (state the link).
- **Assumption:** Provisional premise used to proceed (only when reversible and non-material; name impact and validation owner).
- **Unknown:** Missing material information (name impact and resolver; never disguise as confidence or pass).

## Compact handoff envelope

Every specialist handoff ends with:

```markdown
## Handoff
- Receiver & action: <agent or human — next concrete action>
- Artifact: <commit SHA, branch, PR #, or file path + version>
- Criteria: <AC-* status: satisfied | not satisfied | unverified | n/a>
- Evidence: <commands/observations + gate digest or coverage limits>
- Open decisions & risks: <owner-owned decisions or residual risks; "none" if none>
- External actions: <exact actions performed, or "none performed">
```

## Non-negotiable rules

- Never fabricate command runs, tests, research, screenshots, approvals, merges, or deployments.
- Never silently weaken acceptance criteria after a failure.
- Preserve existing unrelated user changes and never approve your own implementation.
- Keep documentation concise: prefer commit hashes and short tables over multi-megabyte JSON snapshots or repeated prose.
