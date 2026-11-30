---
name: design-module-boundaries
description: Use when a plan introduces or moves responsibility for behavior, authoritative state, or a public contract, including duplicated rules, hidden writes, new consumers, or dependency cycles, or when an existing module has outgrown or outlived its charter and needs a split, merge, extract, re-charter or retirement.
---

<!-- agent-practice-docs: ignore -->

# Design module boundaries

Give each rule and piece of authoritative state one owner. Record the decisions below in the current design or in the existing plan's file structure section before mapping files and tasks. A change within an established boundary follows the normal planning path.

Before changing an established boundary, use [decision records](../decision-records/SKILL.md#check-prior-decisions) to recover its rationale. Use [scope-budget](../scope-budget/SKILL.md) when the change adds modules or other scope.

If the project uses Agent Practice Sprawl, use `agent-practice-sprawl:agent-practice-sprawl` to check the affected charters and line budgets. Return the proposed charter changes and before-and-after `budget_lines` to the active design or plan for review. Include the test lines Agent Practice Sprawl counts against each module.

When an existing working prototype needs these boundaries introduced incrementally, use `refactor-into-modules` to capture behavior and migrate callers.

| Decision | What to record |
| --- | --- |
| Ownership | Name the owner of each affected rule and invariant. Name who can write the authoritative state and how other modules read it. |
| Dependencies | Write each changed edge as `consumer → contract it calls`. Trace real callers. Check for cycles, writes that bypass the owner, and rules duplicated across callers. If infrastructure varies, have the owner define the operations it needs and let application wiring supply the implementation. |
| Consumer compatibility | List existing entry points and the inputs, outcomes, errors, and ordering or retry guarantees callers rely on. Include older persisted data where supported. For an intentional change, identify affected consumers and order the migration so each step keeps its callers working. Use `design-programmatic-interfaces` when an operation gains or changes a programmatic caller. |
| Ownership and import rules | Record each module’s scope, public entry points, callers, permitted imports, and migration exceptions. Use the project’s existing format. A project using Agent Practice Sprawl can follow [Agent Practice Sprawl charters and migrations](references/sprawl-charters.md). |
| Test evidence | Name a repo-native test and its expected outcomes. Exercise the owner through a public operation with controlled dependencies so the test runs independently of unrelated application components. Add a focused integration check where wiring or real storage matters. Check each affected entry point for compatibility or its intended change. |

## Layered drawing example

The document module owns contents, revisions, edit rules, and undo history, and both UI gesture handling and API handlers call its edit contract. Its focused test applies a transform through that contract with a controlled store, then submits an edit against the old revision and asserts a conflict with no state change. The [worked example](references/worked-example-drawing.md#module-boundaries) adds the preview service, shared undo, and older-drawing checks.

## Redesign an existing module

Revisit the boundary when responsibility shifts, callers bypass it, or a change routinely crosses several modules. Decide whether to split, merge, extract, redefine, or retire the boundary. Record the before and after ownership, file moves, permitted dependencies, and the sequence for removing temporary exceptions.

A split is ready when each moved responsibility has one owner, affected callers use its public contract, and tests exercise both behavior and the changed dependencies. Name the scope and deadline for every remaining exception.

## Hand off the design

When a picture clarifies ownership or a cross-module exchange, use the [drawing reference](references/drawing-designs.md). Include the reviewed diagram in the handoff.

Leave the implementer the owners, module responsibilities, permitted dependency edges, migration targets, affected callers, migration order, and expected test outcomes. Use `work-within-a-module` to apply the boundaries during implementation.

Return the boundary and compatibility checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Load the implementation and test skills for the target from [implementation skills](references/implementation-skills.md).
