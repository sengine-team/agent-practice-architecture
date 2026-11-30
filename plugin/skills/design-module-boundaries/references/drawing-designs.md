---
kind: process
status: active
---

# Choose a drawing tool and review the result

Use a drawing when placement, focus, or a sequence of events is easier to review visually. Keep editable source in the project. Use the project's diagram location, or `docs/diagrams/` when it has no existing convention.

Use the tool or format the caller requests. Otherwise follow the project’s convention, or choose a tool that can answer the question. The diagram types below describe what to show. A sequence can be drawn in Mermaid, PlantUML, or another supported tool.

Agent Practice Diagramming owns PlantUML authoring and rendering. When PlantUML is chosen, give `agent-practice-diagramming:explain-with-plantuml` the reader’s question, the relevant evidence, and the requested artifact. Use `agent-practice-diagramming:illustrate-doc` for a specific passage or `agent-practice-diagramming:scan-diagrams` for an inventory. If the companion is unavailable and PlantUML is required, report the missing capability. If the format is open, use another available tool. Review the result against the design.

| Question | Artifact and route |
| --- | --- |
| What fits on screen, and where do controls or panes go? | Sketch the panes and controls. The [Salt wireframes](salt-wireframes.md) illustrate possible layouts. Use plain SVG for precise placement and a local HTML/CSS prototype for responsive behavior. |
| Where does a person or operation branch, retry, or hand off? | Use an activity diagram. Label each branch with its condition and show where a retry rejoins the flow. |
| In what order do people, clients, and services exchange messages? | Use a sequence diagram. Put the participants and messages in time order. Show responses and the branch or retry that changes the outcome. [PlantUML sequences](https://plantuml.com/sequence-diagram) |
| Which system or module owns behavior? | Use a C4 view that names the owner and shows what crosses its boundary. |

## Draw a wireframe the implementer can use

1. Label the task and state. Draw the region hierarchy, primary action, selected item, and focus indicator where they matter. Use realistic labels and align controls on a simple grid.
2. For a layout change, show the wide and compact states side by side. Annotate what moves, how the user returns, and what state survives. Show a failure or empty state if it changes the design decision.
3. Give SVG a `viewBox`, readable text, and a title and description. Use editable text and shapes. Keep shortcuts and relationship notes near the affected controls.
4. Render locally and open the output. Check legibility at the intended size, clipping, overlap, contrast, and whether the drawing matches the action and focus trace. For example, `rsvg-convert wireframe.svg -o /tmp/wireframe.png` renders a review preview. The official Excalidraw CLI is an optional export route for existing Excalidraw sources. [Excalidraw CLI](https://github.com/excalidraw/cli)

## Review the diagram

Open the result at its intended size. Check labels, arrow order, scope, and contrast. For project documentation, link the diagram alongside its editable source. Mark proposed behavior in the picture so readers can distinguish it from observed behavior.
