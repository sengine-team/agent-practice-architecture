---
name: design-domain-states-and-boundaries
description: Use when a design introduces or changes domain states, trust-boundary inputs, multi-step operations, retries, or partial failure, including illegal transitions, unparsed input reaching interior code, or a retry that could repeat an effect.
---
<!-- agent-practice-docs: ignore -->

# Design domain states and boundaries

Name every domain state, reject illegal transitions, and turn untrusted input into a typed value before interior code sees it. A multi-step operation records what already committed and how a retry stays idempotent.

Use `design-module-boundaries` for who owns the state. Use `design-programmatic-interfaces` when a caller must resume or look up a lost outcome. Use `design-data-evolution` when the stored shape of that state changes. Use `agent-practice-builds:fuzz-testing` for untrusted parser, protocol, and serializer boundaries. Use `agent-practice-builds:property-ui-testing` for stateful UI invariant exploration.

| Decision | What to record |
| --- | --- |
| State machine | List the named states, the legal transitions, and the events that cause them. An illegal transition returns a specified rejection and leaves state unchanged. Include the starting state and the terminal states. |
| Trust boundary | At each trust boundary, parse, don't validate: convert untrusted bytes, strings, or messages into a typed value, or reject them. Interior code receives only parsed values. A later check that re-reads the raw input is a second, weaker gate. |
| Partial failure | For a multi-step operation, name each commit point. After a stop, record which steps committed, which did not, and what a returning caller can observe. Do not leave a half-written record that looks finished. |
| Idempotency boundary | Name the unit a retry may repeat without a second effect. Commit the deduplication record with the write, or make the write itself idempotent. Replay a redelivery after commit and before acknowledgement and count one effect. |

## Interrupted import of three files

An import of files A, B, and C is a state machine: `queued`, `saving`, `needs-replacement`, `finished`, `failed`. After A saves, B needs a replacement source. The job stays `needs-replacement`. It does not become `finished`. A retry of A's save uses A's request key and leaves one saved item.

The CLI and the UI both parse the source path at the trust boundary. A missing file is rejected before the save operation runs. Interior save code never re-opens the raw argument to decide whether the path was legal.

## Hand off the design

Leave the implementer the state list, legal transitions, parse rules at each trust boundary, commit points, and the idempotency key or equivalent. Return those checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Use `design-test-boundaries` for the tests that prove illegal transitions, parse failures, and one-effect retries. Load the implementation skill from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
