---
name: design-a-user-flow
description: Use when designing or materially changing how people complete a task through a web, native desktop, mobile, command-line, terminal, or other user interface, especially when a second client must continue the work.
---
<!-- agent-practice-docs: ignore -->

# Design a user flow

Design the human path around the task. When the product promises programmatic access to the same work, build both paths over the same domain operations.

## Describe the task and entry points

1. Name the goal, real entry points, prerequisites, and observable finish. List the domain operations that move the task forward and those needed to resume or recover it.
2. Trace the person's actions through the supported inputs, such as touch, pen, keyboard, pointer, or commands. Start with the project's shipped flows and components, then use [UI patterns](references/ui-patterns.md) to choose familiar platform idioms. Name the reused components, the role of each region, and the primary action. When a layout changes at narrow widths, state where each affected region goes and what the user retains. For example, a split-pane inspector can become a full-screen details view with Back returning to the selected item. For a CLI, identify the existing command, help, and output conventions. Keep presentation and device input handling in the adapter.
3. Wherever the platform supports keyboard interaction, make the task keyboard-operable except for inherently path-dependent input such as drawing a freehand stroke. Use one product key map and keep equivalent actions consistent across views. Define focus entry, traversal, activation, dismissal, and return. Specify which focused control owns each key before app shortcuts run. Preserve text editing, input-method composition, and platform-reserved keys. Use [keyboard navigation](references/keyboard-navigation.md) for patterns and owner-specific conventions.
4. Describe the feedback and next action for the meaningful states, including failure and recovery where relevant. If the task promises direct access, describe what the caller can observe and do through the supported entry point. If it promises handoff, trace how a fresh client finds the work and continues. Use `design-programmatic-interfaces` for the contract.
5. Define acceptance through normal entry points. Replay the human path and compare keyboard behavior in affected and comparable views where supported. When multiple entry points promise the same domain outcome, compare their results. When handoff is promised, verify continuation with a fresh client using only the documented handoff.

In the action trace, name the domain operation behind each action that reads or changes domain state. Focus changes and other presentation-only actions stay in the interface adapter.

For flows spanning narrow and wide layouts, include a **Layout changes** entry for each affected region: wide placement → narrow destination → return action and retained state.

When layout, focus, or a handoff is easier to review visually, include a wireframe or flow diagram in the caller’s preferred format. Use the [drawing reference](references/drawing-designs.md) to choose the artifact and review a local render.

When using Salt, start from the [component recipes](examples/salt-patterns/README.md) and adapt a source file. The [Salt reference](references/salt-wireframes.md) covers controls that Salt cannot draw.

## Drawing example

A person draws a pressure-sensitive stroke, sees when the edit has saved, and captures the document ID. After the app closes, a fresh client starts with that ID and finds the layer and stroke by their stable IDs. If the document changed before an edit landed, the caller sees the conflict and decides whether to reapply. The [worked example](references/worked-example-drawing.md#user-flow) adds the camera and viewport distinction, preview framing, and shared undo.

## Hand off the design

Return the observable acceptance cases to the active design or planning workflow. Reuse the decisions and answers it already has. Raise only open questions that affect the design or its acceptance.

- While the design is in progress, feed the cases into the current design discussion and its spec. With stock Superpowers, put them in the `superpowers:brainstorming` spec and pass that same spec to `superpowers:writing-plans` after approval.
- When implementation planning is underway, put the cases in the owning tasks of the existing plan. Name the normal entry point, the starting state or input, and the expected result. Include the repo-native check that will prove each case.
- When working standalone, return the cases with the design in the requested output.

Leave the implementer the action trace, chosen patterns, key and focus behavior, relevant layout changes, and acceptance checks. Record any unresolved product decisions. Hand off component wiring, event handling, and test code to the applicable implementation guidance.

Name the project's component system or native toolkit in the handoff, if it has one. Describe the intended behavior in platform terms, such as a labeled button opening an inspector and restoring focus on dismissal. Let the implementer map that behavior to the project's installed components, tokens, and APIs. The [component-system reference](references/agent-design-resources.md) gives examples of where to look.

Load the implementation skill for the target from [implementation skills](references/implementation-skills.md).
