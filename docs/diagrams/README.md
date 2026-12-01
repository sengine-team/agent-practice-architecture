---
kind: architecture
status: active
last_verified: 2026-12-01
---

# Architecture diagrams

These PlantUML sources and their rendered SVGs illustrate the [architecture page](../architecture.md). Render a source from this directory with `plantuml -tsvg <file>.puml`.

## Agent Index

- **Kind:** architecture
- **Status:** active
- **Read when:** finding or re-rendering an architecture picture.
- **Search terms:** diagrams, PlantUML, C4, context picture, skill handoffs, install, gate.

## Pictures

- [context.puml](context.puml) → [context.svg](context.svg): C4 context zoom. The plugin, the agent CLIs, your project and the companion plugins. No container picture: the plugin is one piece.
- [names.puml](names.puml): the alias and label registry the C4 picture includes.
- [skill-handoffs.puml](skill-handoffs.puml) → [skill-handoffs.svg](skill-handoffs.svg): inside the plugin. Which skill sends the agent to which, and where results go.
- [install.puml](install.puml) → [install.svg](install.svg): what `install.sh` runs for each agent CLI.
- [gate.puml](gate.puml) → [gate.svg](gate.svg): what `just ci` checks and which files each step reads.
