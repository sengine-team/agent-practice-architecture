---
kind: process
status: active
---

# Decide when a picture helps and what it must show

Use a picture when placement, focus, a sequence of events, or ownership is easier to review visually than in prose. If a written trace or contract already answers the reader's question, leave the picture out.

This reference says when to draw and what the picture must show. Agent Practice Diagramming chooses the drawing tool, draws the picture, and renders it.

## Match the question to the picture

| Reader's question | What the picture must show |
| --- | --- |
| What fits on screen, and where do controls or panes go? | A wireframe of the task's regions, primary action, selected item, and focus indicator, with realistic labels. For a layout change, show the wide and compact states side by side and note what moves, how the user returns, and what state survives. Include a failure or empty state if it changes the decision. |
| Where does a person or operation branch, retry, or hand off? | An activity flow. Label each branch with its condition and show where a retry rejoins the flow. |
| In what order do people, clients, and services exchange messages? | A sequence of participants and messages in time order. Show responses, and the branch or retry that changes the outcome. |
| Where does work cross timers, queues, files, shared stores, or actors—and could a handoff dead-end or overlap? | An interaction-point sequence diagram with every producer, timer or watcher, consumer, and shared store (queues, files, briefs, handoffs, inboxes) on its own explicit lifeline. Show each state write, commit boundary, and wake-up or poll arrow so silent dead-ends and duplicate arrows or consumers stand out visually. |
| Which system or module owns behavior? | A view that names each owner and shows what crosses its boundary. |

## Interaction-point sequence diagrams

Use an interaction-point sequence diagram whenever a workflow hands state asynchronously across timers, queues, files, shared stores, or separate actors. Pair it with the Event × Channel matrix and single-writer transition ownership table in [design-domain-states-and-boundaries](../../design-domain-states-and-boundaries/SKILL.md).

Specify four things for Agent Practice Diagramming so the rendered sequence diagram exposes defects immediately:

1. **Shared stores and timers as explicit lifelines.** Give every shared store (queues, files, briefs, handoffs, inbox, tables) and every timer or file watcher its own lifeline instead of hiding it inside arrow labels. Explicit lifelines make unconsumed writes and competing consumers visually obvious.
2. **Every boundary in four steps.** For each handoff, show the producer write (state handoff) and its commit point. Next, show the wake-up mechanism (push signal or named timer/poller with its trigger condition) and the consumer pickup with its next state or acknowledgement. Include blocked and failure paths, not only the happy path.
3. **Dead-end audit.** Inspect every write landing on a store lifeline. A write with no outgoing wake-up arrow and no polling or watching consumer reading that exact store and state is a **silent dead-end**—fix the wake-up path in the design.
4. **Overlap and race audit.** Two lifelines or arrows triggering or advancing the same lifecycle transition is an **overlap** unless the extra store is explicitly marked derived and read-only; collapse to one authoritative writer. A wake-up arrow sent before its state write commits is a **lost wake-up race**; reorder to commit before notify.

## Hand the drawing to Agent Practice Diagramming

Give the diagramming skill four things: the reader's question, the evidence the picture rests on, the row above that says what it must show, and any format or tool the caller asked for. Diagramming honors that request or chooses the tool.

- For a design question, use `agent-practice-diagramming:explain-with-plantuml`.
- For a specific passage in a document, use `agent-practice-diagramming:illustrate-doc`.
- To find places in a repository where a picture would help, use `agent-practice-diagramming:scan-diagrams`.

If Agent Practice Diagramming is not installed, deliver the design without the picture. List what the picture must show and say that the drawing is still open.

## Check the picture against the design

The picture is right when it answers the reader's question and agrees with the design. Check that each owner, branch condition, message, shared-store lifeline, wake-up trigger, and focus position matches the trace, matrix, or contract. Mark proposed behavior so readers can tell it from observed behavior. Resolve any disagreement, silent dead-end, or competing trigger in the design, not only in the picture.
