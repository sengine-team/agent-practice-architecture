---
kind: decision
status: accepted
date: 2026-12-01
---

# Architecture says when to draw; Diagramming chooses how

## Context and problem

Decision 0001 shipped drawing references and examples with the design skills. Architecture then grew Salt syntax notes, render commands, and a gallery of PlantUML sources. An overnight run on 2026-11-30 added a route for rendering PlantUML without the diagramming plugin. That reversed commit 4e875a2, which had sent PlantUML work to Agent Practice Diagramming. Two plugins now taught how to draw, and they could give different answers.

## Considered options

- Keep drawing guidance in Architecture, with an optional handoff to Diagramming.
- Limit Architecture to when a picture helps and what it must show. Leave the choice of tool, the drawing, and the rendering to Diagramming.

## Decision outcome

Architecture decides when a picture helps and what it must show. Agent Practice Diagramming chooses the tool, draws the picture, and renders it, honoring any format the caller asked for. Without Diagramming installed, Architecture delivers the design and lists what the picture must show.

This replaces the clause in 0001 that ships drawing references and examples with the design skills. The rest of 0001 stands: Architecture is still distributed as a standalone plugin.

The Salt wireframe reference and the Salt gallery moved to Agent Practice Diagramming on 2026-12-01, in its commit 40c0f03, under `plugin/skills/explain-with-plantuml/`. Architecture kept the design advice from the gallery's README, which now lives in `plugin/skills/design-a-user-flow/references/ui-patterns.md`. `plugin/tests/test_diagram_handoff.py` fails if any Markdown file in the shipped skills names a drawing tool or a render command.
