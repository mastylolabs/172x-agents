# Design-First Product Craft and Owner Acceptance

Great software is judged by whether real users can understand, trust, and enjoy using it—not by traceability spreadsheet volume.

## Core design principles

1. **User outcome before internal structure:** Start from the user's actual workflow, mental model, and environment (desktop trading desk, editorial workspace, CLI, or web app).
2. **Visual hierarchy & craft:** Specify layout proportions, primary vs secondary actions, spacing, typography hierarchy, contrast, density, and visual affordances. Avoid generic "engineering demo panels" or raw internal identifiers leaking into UI.
3. **Key states without bloat:** Define only the states actually reachable for the slice—typically normal, empty, loading, validation/error, and recovery/offline—with clear user copy and next action.
4. **Accessibility & ergonomics:** Keyboard navigation, focus order, clear labels, readable contrast, high-DPI/responsive behavior, and predictable shortcuts where relevant.
5. **Thin runnable slices & early owner acceptance:** Validate designs via an interactive build, clickable prototype, or real rendered screenshot within 1–2 vertical slices. Do not accumulate 10+ autonomous waves before owner UX inspection.

## Owner walkthrough checklist

Every user-facing delivery must give the owner:

- One exact launch command or URL for the runnable build.
- A 3–5 step walkthrough exercising the real user workflow end to end.
- Visual or interactive evidence of the actual rendered surface (not just headless unit tests).
- Explicit gaps, rough edges, or open UX trade-offs needing owner judgment.
