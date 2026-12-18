## Summary

Describe the problem and the user-visible or contributor-visible outcome.

## Scope

- [ ] The change stays within V2 minimalist boundaries (no runtime, database, daemon, MCP server, or speculative abstractions).
- [ ] Canonical Markdown under `src/agent_workflows/library/` respects hard byte budgets (`<= 2.5 KB` core, `<= 12 KB` closure, `<= 100 KB` total).
- [ ] Any new or modified specialist includes a version-aligned 6-category evaluation fixture under `evaluations/v1/cases/`.
- [ ] Generated Forge catalog data (`forge/src/data/catalog.generated.json`) was regenerated via script, not edited by hand.
- [ ] Documentation and compatibility claims accurately reflect implemented behavior only.

## Validation

List the commands run and their results (`uv run agents validate`, `uv run ruff check .`, `uv run mypy`, `uv run pytest`, `uv run mkdocs build --strict`, `cd forge && npm test && npm run build`).

## Notes for reviewers

Call out human gates, security implications, compatibility updates, or follow-up work.
