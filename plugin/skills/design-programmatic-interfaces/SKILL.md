---
name: design-programmatic-interfaces
description: Use when a human-facing or LLM-driven application needs a supported API, CLI, MCP tool, library, or programmatic interface so scripts, LLMs, agents, or another client can operate, inspect, edit, preview, or resume domain work (with or without a UI).
---
<!-- agent-practice-docs: ignore -->

# Design programmatic interfaces

Give the UI and programmatic clients the same domain operations. Choose an exposed surface that fits the caller and the existing application. A library, structured CLI, service, or tool binding can expose the contract.

## Specify the contract

1. Name the owner of the authoritative state and operation rules. Describe discovery, typed inputs, constraints, defaults, structured results, errors, and compatibility expectations. Keep pointer handling, focus, and other presentation state in the UI adapter. Convert gestures into explicit domain operations.
2. Give resources that clients must revisit stable IDs. Expose the current editable state and revision by ID, with scoped enumeration of child resources. Define how edits identify their base revision, what a stale edit returns, and how the caller reloads or resolves the conflict.
3. Describe what each operation publishes on success and what callers see after failure. If a write can commit before its response is lost, provide durable outcome lookup by a request reference known before submission, or safe replay that returns the original outcome without repeating the edit. For example, use a caller-supplied key and commit the deduplication record with the write. Define key scope, retention, and what happens if the key is reused with different inputs. Test a lost response after commit, including for a synchronous edit. If work outlives the initiating client, return a retrievable operation ID with status, failure, and result.
4. If the product supports undo, route both entry points through the same history rules. Specify transaction boundaries, undo scope, and how an undo changes the revision. For previews, identify the source revision and resolved camera or framing. An authored camera that is part of the document can be saved as a revisioned edit. If personal viewport preferences persist, give them their own ownership and persistence rules. A preview request can take a one-off frame override.
5. A change is compatible only when both hold: every previously legal input stays legal (requires are weaker or equal), and every promised effect on those inputs still holds (effects are stronger or equal). A stated promise binds even when no test covers it. Give each awkward input one class: normal behavior, a specified rejection that a test checks, or an untested precondition. Mark each observable order, default, and timing as promised or unpromised.

## Example interface for a drawing app

A fresh drawing client starts with a document ID, retrieves revision R with its layer and object IDs, and edits in a declared coordinate space. A pen gesture in the UI commits through the same stroke operation, and an edit against a stale base revision returns a conflict. The [worked example](../design-a-user-flow/references/worked-example-drawing.md#programmatic-interface) adds units, pressure and time samples, preview framing, and the cross-surface tests.

## Hand off the design

Use this skill to decide what a caller can rely on. For example, if an edit commits and the reply is lost, specify how the caller can recover its outcome. Capture that guarantee in the contract and its acceptance cases.

Use a diagram when the caller requests one or when seeing the exchange helps settle a contract question. For a lost reply, show which operation committed, which response went missing, and how the client recovers. When work continues asynchronously across timers, queues, files, or shared stores, pair an interaction-point sequence diagram (with shared stores as explicit lifelines) with an Event × Channel matrix and single-writer transition ownership table. Use `design-domain-states-and-boundaries` to catch silent dead-ends and overlapping triggers. A written contract can stand alone when it answers the question.

If Agent Practice Diagramming is installed, hand it the question, the contract or trace, and any format the caller asked for. It chooses the tool and draws the picture. Otherwise list what the picture must show and mark the drawing open. The [drawing reference](../design-a-user-flow/references/drawing-designs.md) lists what to send. Check the picture against the contract and resolve any open retry rule in the interface design.

Leave the implementer the operation contract, state owner, caller entry points, compatibility expectations, and acceptance cases. Include a verification-stage task to add or update the same shared `docs/features/<slug>.md` map (and `docs/features/README.md`) covering `llm` / programmatic surfaces and any human↔LLM continuation points with stable `feat.<id>` IDs and zero internal code narration once `verify-user-flow` passes; do not publish unshipped behavior as `status: active` at design time. Hand off bindings, storage, protocol wiring, and test code to the applicable implementation guidance.

Return the contract's acceptance cases through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Use `design-module-boundaries` for ownership across modules, `design-domain-states-and-boundaries` for states, trust-boundary parsing, and retry boundaries, and `design-a-user-flow` and `verify-user-flow` for human task design and acceptance evidence. Load the implementation skill for the language from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
