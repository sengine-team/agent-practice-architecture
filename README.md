# Agentic Architecture

Use Agentic Architecture when a coding agent can start writing code before you know what the change should do. Its eight skills help you settle questions you can review before implementation. What happens when a user retries? Which module owns the saved state? How will you tell whether the finished feature works?

For example, ask your agent:

> Use design-a-user-flow to design a resumable file import. Show what happens if the import stops halfway and the user reopens it. Include what we should check in the running app.

Review the proposed flow, its recovery steps, and any wireframe with your team. After implementation, ask the agent to use `verify-user-flow` to exercise the same task and report what it observed. You can use either skill on its own.

## Get started

From a checkout on macOS, Linux, or inside WSL, run the installer for the agent you use. For Codex:

```sh
git clone https://github.com/sengine-team/agentic-architecture.git
cd agentic-architecture
sh ./install.sh codex
```

The installer uses the selected agent’s CLI. It also accepts `claude`, `grok`, and `agy` (Antigravity). For manual skill discovery, installation alternatives, or contributor checks, see the [manual](docs/manual.md).

## Choose a skill

| When you need to… | Ask for |
| --- | --- |
| Design a task, including errors, focus, and recovery | [design-a-user-flow](plugin/skills/design-a-user-flow/SKILL.md) |
| Exercise a task in the running product and capture evidence | [verify-user-flow](plugin/skills/verify-user-flow/SKILL.md) |
| Give scripts or other clients a supported API, CLI, or library interface | [design-programmatic-interfaces](plugin/skills/design-programmatic-interfaces/SKILL.md) |
| Decide which module owns behavior, state, or a public contract | [design-module-boundaries](plugin/skills/design-module-boundaries/SKILL.md) |
| Split existing code in steps while preserving caller behavior | [refactor-into-modules](plugin/skills/refactor-into-modules/SKILL.md) |
| Implement a bounded change within an existing module | [work-within-a-module](plugin/skills/work-within-a-module/SKILL.md) |
| Agree on the responsibilities, dependencies, and size a plan adds | [scope-budget](plugin/skills/scope-budget/SKILL.md) |
| Preserve the reason for a decision a maintainer might revisit | [decision-records](plugin/skills/decision-records/SKILL.md) |

For a concrete design example, browse the [wireframe gallery](plugin/skills/design-a-user-flow/examples/salt-patterns/README.md). Each entry pairs an editable source with its rendered diagram.

## How the companion projects fit

Architecture works on its own. Its installer installs only this plugin. The skills describe when an agent should hand a task to an installed companion or use the project’s existing conventions.

| Companion | When it helps |
| --- | --- |
| [Agentic Diagramming](https://github.com/sengine-team/agentic-diagramming) | When PlantUML is chosen, pass a design question and its source evidence to `agentic-diagramming:explain-with-plantuml`. Use `agentic-diagramming:illustrate-doc` for a passage or `agentic-diagramming:scan-diagrams` to find places a picture would help. Architecture also ships its own [drawing guide](plugin/skills/design-a-user-flow/references/drawing-designs.md). |
| [Agentic Sprawl](https://github.com/sengine-team/agentic-sprawl/blob/master/skills/agentic-sprawl/SKILL.md) | In a project that tracks structural limits, use its module charters and measurements when budgeting a change or checking a refactor. See the [charter example](plugin/skills/design-module-boundaries/references/sprawl-charters.md). |
| [Agentic Docs](https://github.com/sengine-team/agentic-docs/blob/master/docs/user-manual.md) | When a project uses Agentic Docs, `decision-records` directs the agent to find the prior decision, check its status, and bring its rationale back into the design. |
| [Agentic Writing Code](https://github.com/sengine-team/agentic-writing-code) | Once a design is ready to implement, select the language or framework skill from the [implementation guide](plugin/skills/design-a-user-flow/references/implementation-skills.md), then run the target repository’s checks. |
| [Agentic Builds](https://github.com/sengine-team/agentic-builds/blob/main/docs/manual.md) | For contributors to this repository, the optional Builds hook maps direct pytest calls to the project’s `just test` recipe. You can also run `just ci` directly. |

For example, use `design-programmatic-interfaces` to decide what a client should do if its edit succeeds but the reply is lost. Honor the requested drawing format for the sequence diagram. For Mermaid, deliver Mermaid. For PlantUML, hand the exchange to Agentic Diagramming. If you already have a contract and just want a picture of it, start directly with Diagramming. See the [interface design handoff](plugin/skills/design-programmatic-interfaces/SKILL.md#hand-off-the-design).

Licensed under the [Apache License 2.0](LICENSE).
