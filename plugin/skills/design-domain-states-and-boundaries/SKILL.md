---
name: design-domain-states-and-boundaries
description: Use when a design introduces or changes domain states, trust-boundary inputs, multi-step operations, retries, partial failure, or async handoffs across timers, queues, files, shared stores, or actors, including illegal transitions, unparsed input reaching interior code, repeated effects, silent dead-ends, or overlapping transition triggers.
---
<!-- agent-practice-docs: ignore -->

# Design domain states and boundaries

Name every domain state, reject illegal transitions, and turn untrusted input into a typed value before interior code sees it. A multi-step operation records what already committed and how a retry stays idempotent. For async handoffs across timers, queues, files, shared stores, or actors, map each producer, state handoff, wake-up trigger, and consumer. Give every lifecycle transition one authoritative writer to catch silent dead-ends and overlapping triggers.

Use `design-module-boundaries` for who owns the state. Use `design-programmatic-interfaces` when a caller must resume or look up a lost outcome. Use `design-data-evolution` when the stored shape of that state changes. Use `agent-practice-builds:fuzz-testing` for untrusted parser, protocol, and serializer boundaries. Use `agent-practice-builds:property-ui-testing` for stateful UI invariant exploration.

| Decision | What to record |
| --- | --- |
| State machine | List the named states, the legal transitions, and the events that cause them. An illegal transition returns a specified rejection and leaves state unchanged. Include the starting state and the terminal states. |
| Trust boundary | At each trust boundary, parse, don't validate: convert untrusted bytes, strings, or messages into a typed value, or reject them. Interior code receives only parsed values. A later check that re-reads the raw input is a second, weaker gate. |
| Partial failure | For a multi-step operation, name each commit point. After a stop, record which steps committed, which did not, and what a returning caller can observe. Do not leave a half-written record that looks finished. |
| Idempotency boundary | Name the unit a retry may repeat without a second effect. Commit the deduplication record with the write, or make the write itself idempotent. Replay a redelivery after commit and before acknowledgement and count one effect. |
| Interaction points (Event × Channel) | Map every asynchronous handoff as `producer → state handoff → wake-up → consumer` across timers, queues, files, shared stores, and actors. Build an Event × Channel matrix with lifecycle events as rows and channels or stores (queues, files, briefs, handoffs, inboxes, timers, notifications) as columns. Count authoritative write-and-trigger marks per row: **0 marks** is a silent dead-end (output written without notifying or waking the next consumer); **2+ marks** is an overlap unless each extra channel is explicitly declared derived and read-only. Commit durable state before sending its wake-up, and include wake-up paths for blocked and failed states. |
| Single-writer transition ownership | Record a single-writer transition ownership table naming one authoritative artifact per lifecycle transition: transition, authoritative artifact or channel, single writer, wake-up trigger (push signal or named timer/poller with cadence), consumer, and any derived read-only mirrors. Two channels must never compete to own or trigger the same transition (for example, a handoff and a brief both trying to advance or wake the same review step). A derived mirror never triggers transitions or feeds a write. |

## Interaction-point sequence diagram

When a workflow spans timers, queues, files, shared stores, or async actors, pair the Event × Channel matrix and single-writer transition ownership table with an interaction-point sequence diagram. Follow the [drawing reference](../design-a-user-flow/references/drawing-designs.md#interaction-point-sequence-diagrams) to hand the diagram to Agent Practice Diagramming, or list what it must show when Diagramming is not installed. Put shared stores (such as briefs, handoffs, inbox, queues, or files) and timers on explicit lifelines. That layout makes missing wake-ups (silent dead-ends) and duplicate arrows or consumers (overlaps) visually obvious.

## Interrupted import of three files

An import of files A, B, and C is a state machine: `queued`, `saving`, `needs-replacement`, `finished`, `failed`. After A saves, B needs a replacement source. The job stays `needs-replacement`. It does not become `finished`. A retry of A's save uses A's request key and leaves one saved item.

The CLI and the UI both parse the source path at the trust boundary. A missing file is rejected before the save operation runs. Interior save code never re-opens the raw argument to decide whether the path was legal.

## Async worker handoff across shared stores and timers

A background worker runs a dispatched task and reports either `ready-for-merge` or `blocked` to a coordinator. The system has three shared stores (`inbox`, `briefs`, `handoffs`) and a scheduled `reaper-timer`. Before review, the draft design had two defects exposed by the Event × Channel matrix:

| Lifecycle event | `inbox` | `briefs` | `handoffs` | `reaper-timer` | Audit verdict |
| --- | --- | --- | --- | --- | --- |
| `task-dispatched` | trigger | — | — | — | 1 mark: OK |
| `ready-for-merge` | — | trigger | trigger | — | 2 marks: **overlap** (`briefs` and `handoffs` both trigger merge) |
| `task-blocked` | — | — | — | — | 0 marks: **silent dead-end** (worker only wrote a local log; nobody wakes) |

Resolve both defects in a single-writer transition ownership table before writing code:

| Transition | Authoritative artifact | Single writer | Wake-up trigger | Consumer | Derived read-only mirrors |
| --- | --- | --- | --- | --- | --- |
| `queued → running` | `inbox` dispatch entry | Dispatcher | Push signal after commit | Worker | — |
| `running → ready-for-merge` | `briefs` gate record | Worker | `reaper-timer` poll (60s) or push signal after commit | Coordinator | `handoffs` (session summary only) |
| `running → blocked` | `briefs` blocker record | Worker | Push alert to `inbox` after commit | Coordinator | local worker log |

Draw the sequence diagram with `inbox`, `briefs`, `handoffs`, and `reaper-timer` as explicit lifelines. Both original bugs then stand out at a glance: the `task-blocked` write had no outgoing wake-up or poll arrow, and `ready-for-merge` sent competing arrows from both `briefs` and `handoffs` to the coordinator.

## Hand off the design

Leave the implementer the state list, legal transitions, parse rules at each trust boundary, commit points, and the idempotency key or equivalent. For async or multi-actor flows, also leave the Event × Channel matrix, single-writer transition ownership table, and reviewed interaction-point sequence diagram. If Diagramming is not installed, list what the picture must show and mark the drawing open per the [drawing reference](../design-a-user-flow/references/drawing-designs.md). Return those checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Use `design-test-boundaries` for the tests that prove illegal transitions, parse failures, one-effect retries, wake-up delivery (no silent dead-ends), and single-writer transition ownership. Load the implementation skill from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
