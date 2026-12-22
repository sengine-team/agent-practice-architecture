---
name: design-test-boundaries
description: Use when deciding what a test may fake, which adapters share a port contract, or how two surfaces prove the same domain outcome, including mocks of internals, missing adapter suites, or UI and API paths that can drift.
---
<!-- agent-practice-docs: ignore -->

# Design test boundaries

Test the pure core with real values and zero-mock internals. Give each port one shared contract suite that every adapter must pass. Prove cross-surface parity through the public entry points. Do not use an internal mock of the module under test.

Use `design-module-boundaries` for the core, the ports, and the adapters. Use `verify-user-flow` when the same task must be replayed in the running product. Use `agent-practice-builds:fuzz-testing` for untrusted parser, protocol, and serializer boundaries. Use `agent-practice-builds:property-ui-testing` for stateful UI invariant exploration.

| Decision | What to record |
| --- | --- |
| Zero-mock pure core | Core tests call the public operations with real values. They use no mocks, patches, or spies of the core. A fake belongs at a port the core already names, not inside the core. |
| Shared port contract suites | Each port has one contract suite: the operations, errors, and ordering every adapter must honour. Run that suite against every adapter, including the in-memory fake and the real store. An adapter that skips the suite is unproven. |
| Cross-surface parity tests | When two surfaces promise the same domain outcome, run equivalent starting data through each public entry point and compare the results. Include a stale edit or conflict when the contract checks revisions. |
| Anti-internal-mock rules | Do not use an internal mock of the module under test or its private helpers. Mock or fake only a port at the boundary, and only when the real adapter is slow, flaky, or outside the process. A test that only checks mock calls has not proved the domain outcome. |

## Drawing edit through UI and API

The document core applies a transform and returns the new geometry and revision. Its tests use a real in-memory store, not a mock of `apply_transform`. The store port has one contract suite: save, load by ID, and conflict on a stale revision. The in-memory fake and the file store both run that suite.

The UI gesture and the API edit both commit through the same stroke operation. A parity test draws the same stroke on each surface and compares geometry, layer membership, and revision. A test that patches the UI handler's private save helper can pass while the API path writes a different record.

## Hand off the design

Leave the implementer the core test rule, each port's contract suite, the adapters that must run it, and the parity cases. Return those checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Load the implementation skill from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
