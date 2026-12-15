# Agent Practice Architecture

Agent Practice Architecture is a plugin of eleven design skills for coding agents: Claude Code, Codex, Grok, and Antigravity (`agy`). The skills help an agent settle design questions you can review before anyone writes code. What happens when a user retries? Which module owns the saved state? How will you tell whether the finished feature works? You install all eleven skills together, and the agent picks the one that fits your request.

## Quick start

These steps work on macOS, Linux, or inside WSL. Install your agent's CLI first, in the same environment.

1. Clone this repository.

   ```sh
   git clone https://github.com/sengine-team/agent-practice-architecture.git
   cd agent-practice-architecture
   ```

2. Run the installer with the name of your agent: `claude`, `codex`, `grok`, or `agy`.

   ```sh
   ./install.sh --host codex
   ```

   To confirm a Codex install, run `codex plugin list --marketplace agent-practice-architecture-local` and look for `installed, enabled`. The [manual](docs/manual.md) gives the check for each agent.

3. Start a new session in your agent and try a first prompt:

   > Use design-a-user-flow to design a resumable file import. Show what happens if the import stops halfway and the user reopens it. Include what we should check in the running app.

The agent should return the flow step by step, with its failure and recovery states and a list of checks. Review that with your team. After implementation, ask the agent to use `verify-user-flow` to exercise the same task in the running app and report what it saw.

The [manual](docs/manual.md) covers what the installer changes for each agent, how to confirm the skills loaded, updating, uninstalling, and agents without a plugin installer. For how the skills relate to each other, see [docs/architecture.md](docs/architecture.md).

## Which skill to use

| When you need to… | Ask for |
| --- | --- |
| Design how people complete a task, including errors, focus, and recovery | [design-a-user-flow](plugin/skills/design-a-user-flow/SKILL.md) |
| Run a task in the real product and capture evidence that it works | [verify-user-flow](plugin/skills/verify-user-flow/SKILL.md) |
| Give scripts, agents, or other clients a supported API, CLI, or library | [design-programmatic-interfaces](plugin/skills/design-programmatic-interfaces/SKILL.md) |
| Decide which module owns a behavior, some state, or a public contract | [design-module-boundaries](plugin/skills/design-module-boundaries/SKILL.md) |
| Name domain states, parse at trust boundaries, bound retries, and map async handoffs against dead-ends or overlaps | [design-domain-states-and-boundaries](plugin/skills/design-domain-states-and-boundaries/SKILL.md) |
| Evolve stored data without breaking older records | [design-data-evolution](plugin/skills/design-data-evolution/SKILL.md) |
| Decide what tests may fake and which contracts adapters share | [design-test-boundaries](plugin/skills/design-test-boundaries/SKILL.md) |
| Split tangled code into modules in steps, without breaking callers | [refactor-into-modules](plugin/skills/refactor-into-modules/SKILL.md) |
| Make a bounded change inside one existing module | [work-within-a-module](plugin/skills/work-within-a-module/SKILL.md) |
| Agree on how many modules, dependencies, and lines a plan may add | [scope-budget](plugin/skills/scope-budget/SKILL.md) |
| Record why a decision was made, for whoever revisits it | [decision-records](plugin/skills/decision-records/SKILL.md) |

Each skill includes a worked example. In design-a-user-flow, read “Find an interrupted import after relaunch”. In design-module-boundaries, read “When two repositories use the same recipe name”.

## Companion plugins

Each companion is a separate plugin that you install on its own. Architecture's skills say when to hand work to an installed companion. Without one, the agent follows the project's existing conventions.

| Companion | When it helps |
| --- | --- |
| [Agent Practice Diagramming](https://github.com/sengine-team/agent-practice-diagramming) | Architecture decides when a picture helps and what it must show. Diagramming chooses the tool, draws the picture, and renders it. Pass it a design question and its evidence with `agent-practice-diagramming:explain-with-plantuml`. Use `agent-practice-diagramming:illustrate-doc` for a passage, or `agent-practice-diagramming:scan-diagrams` to find places a picture would help. See the [drawing reference](plugin/skills/design-a-user-flow/references/drawing-designs.md). |
| [Agent Practice Sprawl](https://github.com/sengine-team/agent-practice-sprawl/blob/master/skills/agent-practice-sprawl/SKILL.md) | In a project that tracks structural limits, the skills use its module charters and measurements to budget a change or check a refactor. See the [charter example](plugin/skills/design-module-boundaries/references/sprawl-charters.md). |
| [Agent Practice Docs](https://github.com/sengine-team/agent-practice-docs/blob/master/docs/user-manual.md) | In a project that uses Agent Practice Docs, `decision-records` finds the earlier decision, checks its status, and brings its reasons back into the design. |
| [Agent Practice Writing Code](https://github.com/sengine-team/agent-practice-writing-code) | Once a design is ready to build, pick the language or framework skill from the [implementation guide](plugin/skills/design-a-user-flow/references/implementation-skills.md), then run the target repository's checks. |
| [Agent Practice Builds](https://github.com/sengine-team/agent-practice-builds/blob/master/docs/manual.md) | For contributors to this repository. Its optional hook maps direct pytest calls to the project's `just test` recipe. You can also run `just ci` directly. |

For example, use `design-programmatic-interfaces` to decide what a client should do when its edit succeeds but the reply is lost. The skill says what the sequence picture must show. Diagramming draws it in the format the reader asked for, or chooses one. If you already have a design and only want a picture of it, go straight to Diagramming. See “Hand off the design” in the [interface design skill](plugin/skills/design-programmatic-interfaces/SKILL.md).

Licensed under the [Apache License 2.0](LICENSE).
