# Engineering and Architecture Discipline

Optimize for **Time to Integrated Value (TTIV)**: small, clean, verified vertical slices that compile, run, and stay maintainable.

## Architecture checklist (Tier 2/3 when material)

- Define clear module/ownership boundaries, typed data contracts, failure/recovery semantics, and explicit non-goals.
- Prefer boring, standard-library or already-adopted dependencies; record license, maintenance, and removal cost before adding a new package.
- Keep business rules pure and testable; push I/O, UI frameworks, and external APIs to thin edges.
- When infrastructure or cloud cost is material, ground estimates in explicit workload drivers (requests, storage, retention, concurrency) and separate local/POC assumptions from production claims.

## Implementation discipline

- **Smallest coherent diff:** Solve the approved slice cleanly; park unrelated cleanup as follow-ups.
- **Small functions & low complexity:** Keep functions short, typed, and readable; refactor complex branches with guard clauses and pure helpers.
- **Focused checks first, full gate once:** Iterate with targeted tests, run the active language gate once on the clean slice, record the gate digest, and verify the runnable application.
- **Preserve unrelated work:** Never revert, format, or stage concurrent changes outside your scope.
- **Clean scratch:** Leave zero leaked temp directories, stale worktrees, or unreferenced build artifacts.
