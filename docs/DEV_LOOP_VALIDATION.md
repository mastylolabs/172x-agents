# Experimental status: `dev-loop`

`dev-loop` is experimental on Codex, Claude Code, and Gemini CLI. It is a host-coordinated Markdown
workflow, not a deterministic workflow engine. The historical observation below was a Codex run;
adding native skill projections for other hosts is not evidence that coordination is reliable.

## Observed limitation — 2026-08-12

An internal GitHub playground run passed environment diagnostics and successfully completed these
steps:

- created the feature branch, `feature/add-greet`;
- implemented and committed the greeting task;
- pushed the branch and opened a GitHub pull request.

The host then dispatched the then-current `brief` role twice and later the then-current `qa` role
twice, followed by repeated waits without a completed handoff. Those historical identifiers are
now `brief-author` and `qa-engineer`. This is direct evidence that the current prompt-only
coordinator does not yet guarantee exactly-once delegation or reliable bounded completion.

The run was stopped before treating QA or review evidence as trustworthy. No merge occurred. The
visible recovery artifacts—the branch, commit, and pull request—remained available for inspection.

## Current rule

Do not claim that `dev-loop` is fully autonomous until repeated live tests show that it can:

1. dispatch every dependent role exactly once;
2. receive and preserve each required handoff;
3. enforce the two-review-return limit; and
4. safely resume or escalate after interruption.

172X records this failure rather than adding a workflow engine prematurely. The next investigation is whether supported Codex subagent controls can provide dependable stage completion; if not, the owner must decide whether deterministic coordination machinery is justified.
