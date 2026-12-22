---
name: design-a-user-flow
description: Use when designing or materially changing how people complete a task through a web, native desktop, mobile, command-line, terminal, or other user interface, especially when a second client must continue the work.
---
<!-- agent-practice-docs: ignore -->

# Design a user flow

Design the human path around the task. When the product promises programmatic access to the same work, build both paths over the same domain operations. Send random invariant exploration to `agent-practice-builds:property-ui-testing`.

## Describe the task and entry points

Before tracing the flow, look for the surface charter. In `agent-practice-sprawl.toml`, find the `[[module]]` that owns the touched surface and open the file its `parent` key names, usually `docs/charters/<surface>.md`. If that charter's own `parent` is non-empty, read the app charter it names, then stop. Treat the charter's rules and its `reference` command, screen, endpoint or tool as the project's shipped conventions; use the references below only for what it leaves open. When no module, `parent` or charter exists, skip this and use the generic guidance. Do not read unrelated modules to infer conventions a charter already records.

1. Name the goal, real entry points, prerequisites, and observable finish. List the domain operations that move the task forward and those needed to resume or recover it.
2. Trace the person's actions through the supported inputs, such as touch, pen, keyboard, pointer, or commands. Start with the project's shipped flows and components, then use [UI patterns](references/ui-patterns.md) to choose familiar platform idioms. Name the reused components, the role of each region, and the primary action. Check wording, status marks, and decoration against [interface wording and decoration](references/ui-copy-and-decoration.md). When a layout changes at narrow widths, state where each affected region goes and what the user retains. For example, a split-pane inspector can become a full-screen details view with Back returning to the selected item. For a CLI, identify the existing command, help, and output conventions. Keep presentation and device input handling in the adapter.
3. Wherever the platform supports keyboard interaction, make the task keyboard-operable except for inherently path-dependent input such as drawing a freehand stroke. Use one product key map and keep equivalent actions consistent across views. Define focus entry, traversal, activation, dismissal, and return. Specify which focused control owns each key before app shortcuts run. Preserve text editing, input-method composition, and platform-reserved keys. Use [keyboard navigation](references/keyboard-navigation.md) for patterns and owner-specific conventions.
4. Describe the feedback and next action for the meaningful states, including failure and recovery where relevant. If the task promises direct access, describe what the caller can observe and do through the supported entry point. If it promises handoff, trace how a fresh client finds the work and continues. Use `design-programmatic-interfaces` for the contract.
5. Define acceptance through normal entry points. Replay the human path and compare keyboard behavior in affected and comparable views where supported. When multiple entry points promise the same domain outcome, compare their results. When handoff is promised, verify continuation with a fresh client using only the documented handoff.

In the action trace, name the domain operation behind each action that reads or changes domain state. Focus changes and other presentation-only actions stay in the interface adapter.

For flows spanning narrow and wide layouts, include a **Layout changes** entry for each affected region: wide placement → narrow destination → return action and retained state.

When layout, focus, or a handoff is easier to review visually, include a wireframe or flow diagram. The [drawing reference](references/drawing-designs.md) says what the picture must show and how to hand it to Agent Practice Diagramming, which chooses the tool and draws it. Without Diagramming, list what the picture must show and mark the drawing open.

## Keyboard reorder at the end of a list

A strip of scans lets the user move the selected scan earlier or later. Start with scans 018, 020, 019 in that order. Give 019 selection and keyboard focus. Only the selected scan is in the strip's Tab sequence, followed by the available Move buttons.

Choose where focus goes after the move. Keeping it on **Move earlier** saves a Tab press for repeated moves, but that button becomes unavailable at the first position. For this strip, return focus to scan 019 by its stable ID after each move. Following its old position would transfer focus to a different scan. Leave selection on 019 and expose the new position in a status message.

| Keyboard action | Expected order | Focus and feedback |
| --- | --- | --- |
| Tab to **Move earlier**, then Enter | 018, 019, 020 | Focus returns to 019. Status reads “Scan 019 moved to position 2 of 3.” |
| Repeat Tab, Enter | 019, 018, 020 | Focus returns to 019. Status reports position 1 of 3. **Move earlier** is disabled. |
| Tab once | 019, 018, 020 | Focus reaches **Move later**. Traversal leaves the order intact. |

In the running product, inspect the focused item after the list redraws and verify that the order and selection agree. Check spoken feedback with the target assistive technology. A visible status message alone establishes only its text.

## Find an interrupted import after relaunch

An import of three files stops after A saves. B needs a replacement source, and C is waiting. The user closes the app and starts the next session on the library screen, with no import ID or deep link.

1. The user opens **Recent imports** and chooses the interrupted row for import 042. Showing the status and saved count in the library costs a row, but a returning user finds the job without remembering its ID.
2. The detail view shows one of three saved. **View saved scans** lists A once. The user selects B and chooses its replacement source.
3. The user chooses **Resume import**. Reopened from Recent imports, the finished job holds three saved files, one each for A, B, and C. A keeps its original saved item ID, which shows the resume did not replace it.

Give the verifier this fixture, the entry route, and the expected count and IDs.

## Drawing example

A person draws a pressure-sensitive stroke, sees when the edit has saved, and captures the document ID. After the app closes, a fresh client starts with that ID and finds the layer and stroke by their stable IDs. If the document changed before an edit landed, the caller sees the conflict and decides whether to reapply. The [worked example](references/worked-example-drawing.md#user-flow) adds the camera and viewport distinction, preview framing, and shared undo.

## Hand off the design

Return the observable acceptance cases to the active design or planning workflow. Reuse the decisions and answers it already has. Raise only open questions that affect the design or its acceptance.

- While the design is in progress, feed the cases into the current design discussion and its spec. With stock Superpowers, put them in the `superpowers:brainstorming` spec and pass that same spec to `superpowers:writing-plans` after approval.
- When implementation planning is underway, put the cases in the owning tasks of the existing plan. Name the normal entry point, the starting state or input, and the expected result. Include the repo-native check that will prove each case, plus a verification-stage task to add or update `docs/features/<slug>.md` (and `docs/features/README.md`) with stable slug-independent `feat.<id>` sub-feature IDs, `actors`, and `surfaces` once `verify-user-flow` passes. Do not publish unshipped behavior as `status: active` in `docs/features/` at design time, and keep `docs/architecture/` slim for boundaries and invariants.
- When working standalone, return the cases with the design in the requested output.

Leave the implementer the action trace, chosen patterns, key and focus behavior, relevant layout changes, and acceptance checks. When the change has visible strings or styling, point the implementer to [interface wording and decoration](references/ui-copy-and-decoration.md), since most of those problems enter while the markup is written. Record any unresolved product decisions. Hand off component wiring, event handling, and test code to the applicable implementation guidance.

Name the project's component system or native toolkit in the handoff, if it has one. Describe the intended behavior in platform terms, such as a labeled button opening an inspector and restoring focus on dismissal. Let the implementer map that behavior to the project's installed components, tokens, and APIs. The [component-system reference](references/agent-design-resources.md) gives examples of where to look.

Load the implementation skill for the target from [implementation skills](references/implementation-skills.md).
