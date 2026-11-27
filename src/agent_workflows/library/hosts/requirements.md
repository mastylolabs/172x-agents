## Host requirements

Use the host's native delegation tools with each specialist's complete canonical role and
handoff inputs. These skills do not register custom subagent types. Before starting a workflow,
verify that this session can delegate independent implementation, QA, and review. If required
delegation is unavailable or disabled, stop and explain the missing capability; ask the user for
a capable session or independent human handoff. Never substitute coordinator self-review or
silently skip a stage. Parallel work is optional; independence and human gates are required.
Respect native skill activation consent and permissions. Direct specialist skills can be used
without workflow delegation.

When no named 172X subagent is registered, supply the complete role to a native general-purpose
subagent instead of inventing a subagent type. Gemini CLI's built-in `generalist`, when available,
can carry those role instructions in a separate context. Do not launch nested host CLIs to
simulate delegation or bypass missing native tools.

Resolve references and assets relative to this installed `172x-agents` directory. In wrapper
paths, resolve environment variables with the stated home-directory fallback; these are file
paths, not commands to execute.
