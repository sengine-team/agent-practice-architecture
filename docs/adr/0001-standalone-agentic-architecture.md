---
kind: decision
status: accepted
date: 2026-11-29
---

# Distribute Agentic Architecture from its own repository

## Context and problem

The design and diagramming skills have different purposes. The design skills also need to work in projects with their own paths, keyboard conventions, and checks.

## Considered options

- Distribute architecture and diagramming skills separately. The architecture plugin can carry the drawing guidance and examples it uses, with an optional handoff to a diagramming plugin.
- Bundle architecture and diagramming skills. A single package would carry both sets of skills, references, and tests.

## Decision outcome

Distribute the architecture skills as a standalone plugin. Ship the drawing references and examples with the design skills. When Agentic Diagramming is installed, the architecture skills can hand off work to it. Project instructions supply conventions, paths, and approval thresholds. The plugin includes optional Agentic Sprawl guidance. Claude and Codex install through marketplace manifests. Grok and Antigravity install directly from the plugin directory.

The clause shipping drawing references and examples with the design skills is replaced by [0002](0002-diagramming-owns-drawing.md).
