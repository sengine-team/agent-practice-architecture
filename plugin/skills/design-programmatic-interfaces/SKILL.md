---
name: design-programmatic-interfaces
description: Use when a human-facing application needs a supported API, CLI, library, or tool interface so scripts, agents, or another client can inspect, edit, preview, or resume the same domain work, such as a document, drawing, or scene.
---
<!-- agentic-docs: ignore -->

# Design programmatic interfaces

Give the UI and programmatic clients the same domain operations. Choose an exposed surface that fits the caller and the existing application. A library, structured CLI, service, or tool binding can expose the contract.

## Specify the contract

1. Name the owner of the authoritative state and operation rules. Describe discovery, typed inputs, constraints, defaults, structured results, errors, and compatibility expectations. Keep pointer handling, focus, and other presentation state in the UI adapter. Convert gestures into explicit domain operations.
2. Give resources that clients must revisit stable IDs. Expose the current editable state and revision by ID, with scoped enumeration of child resources. Define how edits identify their base revision, what a stale edit returns, and how the caller reloads or resolves the conflict.
3. Describe what each operation publishes on success and what callers see after failure. If a write can commit before its response is lost, provide durable outcome lookup by a request reference known before submission, or safe replay that returns the original outcome without repeating the edit. For example, use a caller-supplied key and commit the deduplication record with the write. Define key scope, retention, and what happens if the key is reused with different inputs. Test a lost response after commit, including for a synchronous edit. If work outlives the initiating client, return a retrievable operation ID with status, failure, and result.
4. If the product supports undo, route both entry points through the same history rules. Specify transaction boundaries, undo scope, and how an undo changes the revision. For previews, identify the source revision and resolved camera or framing. An authored camera that is part of the document can be saved as a revisioned edit. If personal viewport preferences persist, give them their own ownership and persistence rules. A preview request can take a one-off frame override.

## Example interface for a drawing app

A fresh drawing client starts with a document ID, retrieves revision R with its layer and object IDs, and edits in a declared coordinate space. A pen gesture in the UI commits through the same stroke operation, and an edit against a stale base revision returns a conflict. The [worked example](references/worked-example-drawing.md#programmatic-interface) adds units, pressure and time samples, preview framing, and the cross-surface tests.

## Hand off the design

Use this skill to decide what a caller can rely on. For example, if an edit commits and the reply is lost, specify how the caller can recover its outcome. Capture that guarantee in the contract and its acceptance cases.

When a picture would help someone review the guarantee, give `agentic-diagramming:explain-with-plantuml` one question, the relevant contract or trace, and the artifact you need. For the lost reply, ask for a sequence diagram showing the commit, the missing reply, and the caller’s recovery operation. Label proposed behavior as proposed. Diagramming returns the answer, editable source, rendered image when available, and render and inspection status. Check the result against the contract. If the picture exposes an undecided retry rule, resolve it in the interface design before updating the diagram.

If Diagramming is unavailable, use the [local drawing reference](references/drawing-designs.md). A written contract is sufficient when the sequence is clear and the caller has not requested a diagram.

Leave the implementer the operation contract, state owner, caller entry points, compatibility expectations, and acceptance cases. Hand off bindings, storage, protocol wiring, and test code to the applicable implementation guidance.

Return the contract's acceptance cases through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Use `design-module-boundaries` for ownership across modules, and `design-a-user-flow` and `verify-user-flow` for human task design and acceptance evidence. Load the implementation skill for the language from [implementation skills](references/implementation-skills.md).
