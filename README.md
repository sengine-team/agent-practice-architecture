# Agent Practice Architecture

Use Agent Practice Architecture when a coding agent can start writing code before you know what the change should do. Its eight skills help you settle questions you can review before implementation. What happens when a user retries? Which module owns the saved state? How will you tell whether the finished feature works?

For example, ask your agent:

> Use design-a-user-flow to design a resumable file import. Show what happens if the import stops halfway and the user reopens it. Include what we should check in the running app.

Review the proposed flow, its recovery steps, and any wireframe with your team. After implementation, ask the agent to use `verify-user-flow` to exercise the same task and report what it observed. You can use either skill on its own.

## Get started

From a checkout on macOS, Linux, or inside WSL, run the installer for the agent you use. For Codex:

```sh
git clone https://github.com/sengine-team/agent-practice-architecture.git
cd agent-practice-architecture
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

In the [user-flow skill](plugin/skills/design-a-user-flow/SKILL.md), follow “Find an interrupted import after relaunch” from the library screen to the final file count. For a module ownership decision, open the module-boundaries skill above and try “When two repositories use the same recipe name.”

## How the companion projects fit

Install each Agent Practices plugin separately. Architecture’s skills explain when to hand a task to an installed companion and when to follow the project’s existing conventions.

| Companion | When it helps |
| --- | --- |
| [Agent Practice Diagramming](https://github.com/sengine-team/agent-practice-diagramming) | Architecture decides when a picture helps and what it must show. Diagramming chooses the tool, draws the picture, and renders it. Pass a design question and its evidence to `agent-practice-diagramming:explain-with-plantuml`, use `agent-practice-diagramming:illustrate-doc` for a passage, or use `agent-practice-diagramming:scan-diagrams` to find places a picture would help. See the [drawing reference](plugin/skills/design-a-user-flow/references/drawing-designs.md). |
| [Agent Practice Sprawl](https://github.com/sengine-team/agent-practice-sprawl/blob/master/skills/agent-practice-sprawl/SKILL.md) | In a project that tracks structural limits, use its module charters and measurements when budgeting a change or checking a refactor. See the [charter example](plugin/skills/design-module-boundaries/references/sprawl-charters.md). |
| [Agent Practice Docs](https://github.com/sengine-team/agent-practice-docs/blob/master/docs/user-manual.md) | When a project uses Agent Practice Docs, `decision-records` directs the agent to find the prior decision, check its status, and bring its rationale back into the design. |
| [Agent Practice Writing Code](https://github.com/sengine-team/agent-practice-writing-code) | Once a design is ready to implement, select the language or framework skill from the [implementation guide](plugin/skills/design-a-user-flow/references/implementation-skills.md), then run the target repository’s checks. |
| [Agent Practice Builds](https://github.com/sengine-team/agent-practice-builds/blob/main/docs/manual.md) | For contributors to this repository, the optional Builds hook maps direct pytest calls to the project’s `just test` recipe. You can also run `just ci` directly. |

For example, use `design-programmatic-interfaces` to decide what a client should do if its edit succeeds but the reply is lost. The skill says what the sequence must show. Diagramming draws it in the format the reader asked for, or chooses one. If you already have a contract and just want a picture of it, start directly with Diagramming. See “Hand off the design” in the [interface design skill](plugin/skills/design-programmatic-interfaces/SKILL.md).

Licensed under the [Apache License 2.0](LICENSE).
