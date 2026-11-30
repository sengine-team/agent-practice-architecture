---
name: scope-budget
description: Use when a proposed plan adds modules, services, protocols, wrappers, or a substantial amount of code.
---

# Budget the scope of a change

Write a short scope budget in the active plan before it is approved. If there is no plan yet, carry the budget forward with the design. List the new responsibilities, interfaces, dependencies, and approximate code size. Tie each addition to a requested outcome and name its first caller. Account for removals and identify temporary adapters with their removal condition.

Use limits the project already declares. Where it has none, propose a budget. Discuss increases before implementing work outside the agreed scope. Record substantive rejected options with the decision.

Check existing project code and established libraries before implementing parsing, IPC, authentication, retries, filesystem watching, or time handling. Record the viable choices and why the proposed one fits.

If the project uses Agent Practice Sprawl, use `agent-practice-sprawl:agent-practice-sprawl` for its configured limits, module charters, and library search rules. Put its `Complexity budget` and `Library search` sections in the active plan. Run `agent-practice-sprawl plan-lint` for plans covered by the project's configured globs, and return findings to the planner. If the tool is unavailable, record the pending check and use the project's declared limits.

Review the budget again when the plan changes. A refactor should show which existing responsibilities move and which genuinely new responsibilities it adds.
