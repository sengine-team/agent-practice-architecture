---
name: verify-user-flow
description: Use when asked to verify a task through a web, native desktop, mobile, command-line, terminal, MCP tool, API, or other human- or LLM-driven interface, including tasks that continue across human and programmatic surfaces.
---

<!-- agent-practice-docs: ignore -->

# Verify a user flow

Verify the task in the running product with the actual input and observable outcomes. Use the repository's normal entry points, runners, and gates. Use `design-a-user-flow` for defining missing user flows and `design-programmatic-interfaces` when the supported programmatic contract needs design. Send random invariant exploration to `agent-practice-builds:property-ui-testing`.

1. **Set the starting state and expectations.** Read `docs/features/README.md` (noting its Coverage line), the affected `docs/features/<slug>.md` (if present), and `.agents/skills/verify-app/SKILL.md` (if present) first to pull documented entry points, stable `feat.<id>` sub-feature IDs, and gotchas for human and LLM surfaces. Record the goal, entry point, build, role, fixture, reset procedure, and settings that affect the result. Specify the actions and expected feedback, state changes, and persistence after reopening or reconnecting. Include a relevant failure or cancellation and what recovery should preserve.
2. **Replay the actual interaction.** Use the supported gesture, keystrokes, or controls on the running build. Check feedback and resulting content or state. Verify the chosen [UI patterns](../design-a-user-flow/references/ui-patterns.md) at relevant widths or zoom levels. Check accessible names, status announcements, and non-color cues where the flow uses them. Use screenshots alongside behavioral assertions. For a discoverability claim, give a participant the goal and record wrong turns and help. Attribute automated checks, expert inspection, and participant observations separately.
3. **Verify keyboard consistency wherever the affected surface supports keyboard input.** Run the key path in the changed view and a comparable view where one exists. Assert consistent action, focus order, visible focus, and focus return after dismissal or content changes. Test that editable controls and input-method composition retain their keys. For app shortcut changes, name and replay a relevant platform or assistive-technology command in the target environment and assert that it still works without triggering the app action. Record unavailable combinations as Unrun. Follow [keyboard navigation](../design-a-user-flow/references/keyboard-navigation.md) for replay cases and owner-specific conventions.
4. **Check promised programmatic access and continuation.** Compare outcomes over equivalent starting data through the supported entry points. For a promised handoff, close or disconnect the initiating client at the specified boundary. Give a fresh client only the documented references and normal access, then verify it can inspect the work and finish the next meaningful action. If a mutation can be retried after a lost response, keep its pre-submission request reference and drop the response after commit. Use that same reference for lookup or replay. Assert that it returns the original outcome and that exactly one effect committed. Exercise cross-surface undo when supported.
5. **Record the evidence and update `docs/features/`.** For each check (keyed by its stable `feat.<id>` sub-feature ID when present), record the expected and observed outcomes, replay steps or command, and evidence location and source. Mark it `Pass` for an observed match, `Fail` for an observed mismatch, or `Unrun (<reason>)`. Record unsupported inputs such as pen pressure, report required gaps, and retain failed attempts alongside successful retries.

   - **Receipt evidence.** Use `verification-receipt record` to write commit-pinned receipts. Cite the receipt path and its stage (`sandbox-install`, `live-install`, or `live-capture`). Support an "installed" or "live" claim only with a `live-install` or `live-capture` receipt that shows the claimed outcome.
   - **Other evidence.** Label offscreen tests `offscreen-test` and sandbox harnesses `sandbox-harness`. Mark both as evidence without a receipt.
   - **Before live install.** Write or update `docs/features/<slug>.md` with `install_kind` and `source_paths` in the commit to install. Use `verification-receipt verify --repo <path> --sha <commit> --base <base>` to check the required `sandbox-install` receipts for that change.

   Only after verification in the running build passes, finalize the affected `docs/features/<slug>.md` (`status: active`, today's `last_verified`, zero internal code narration) and update `docs/features/README.md` in the same PR.

The record includes these checks whenever their condition holds:

- **Keyboard parity**, when keys or focus changed: the same key path in the changed view and a comparable view.
- **Assistive-technology collision**, when app shortcuts changed: target environment and assistive technology, one documented command, expected assistive action, and expected absence of an app action. Use Unrun if the target setup is unavailable. A browser or OS shortcut check is a separate row.
- **Layout at each width**, when a layout adapts: where each affected region goes at the narrow width, the return action, and the state retained on return.
- **Fresh-client continuation**, when handoff is promised: the references given to the fresh client and the next action it completed.
- **Wording and decoration**, when visible strings or styling changed: the [inspection checks](../design-a-user-flow/references/ui-copy-and-decoration.md#checks-to-record), recorded as expert inspection.
- **Lost response**, when a mutation can be retried: the pre-submission request reference, the dropped response, and the count of committed effects.

## Example: layered drawing

Draw a pressure-varying path through the UI, save, reopen, and check retained stroke data and the preview frame. On a reset copy, give a fresh client only the document ID, repeat the equivalent edits, and compare its results with the UI path, including a stale edit that must conflict without changing content. The [worked example](../design-a-user-flow/references/worked-example-drawing.md#verification) lists every assertion.

## Route stack and platform work

Use the product's actual surface and input. For a phone, replay touch gestures on a supported device or simulator and check supported external-keyboard behavior. For a native desktop app, use its native controls and supported input devices. For a CLI, invoke the documented commands and check output and exit status. For a terminal UI, drive keys through the terminal and check the visible response. For a web app, drive the rendered page in a browser.

Load the implementation skill for the change from [implementation skills](../design-a-user-flow/references/implementation-skills.md). Follow the target platform's test setup and the repository's existing gates.
