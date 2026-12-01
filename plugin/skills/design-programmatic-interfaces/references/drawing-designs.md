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
| Which system or module owns behavior? | A view that names each owner and shows what crosses its boundary. |

## Hand the drawing to Agent Practice Diagramming

Give the diagramming skill four things: the reader's question, the evidence the picture rests on, the row above that says what it must show, and any format or tool the caller asked for. Diagramming honors that request or chooses the tool.

- For a design question, use `agent-practice-diagramming:explain-with-plantuml`.
- For a specific passage in a document, use `agent-practice-diagramming:illustrate-doc`.
- To find places in a repository where a picture would help, use `agent-practice-diagramming:scan-diagrams`.

If Agent Practice Diagramming is not installed, deliver the design without the picture. List what the picture must show and say that the drawing is still open.

## Check the picture against the design

The picture is right when it answers the reader's question and agrees with the design. Check that each owner, branch condition, message, and focus position matches the trace or contract. Mark proposed behavior so readers can tell it from observed behavior. Resolve any disagreement in the design, not only in the picture.
