# Agentic Architecture

Agentic Architecture provides eight skills for designing and verifying user flows, programmatic interfaces, and module boundaries. It also covers refactoring, scope budgeting, and decision records. The skills include local drawing guidance and examples. If your project has Agentic Diagramming installed, use `agentic-diagramming:explain-with-plantuml` to answer a design question with a diagram.

On macOS, Linux, or inside a WSL distribution, clone this repository and run the command for your agent from the checkout root. Install the agent’s CLI in the same environment first.

```bash
sh ./install.sh claude
sh ./install.sh codex
sh ./install.sh grok
sh ./install.sh agy
```

If you use `just`, `just install <agent>` runs the same installer. Each command installs for one agent. All four use the same skills under `plugin/`. Claude and Codex use this repository's marketplace manifests. Grok and Antigravity (`agy`) accept the plugin directory directly. Each CLI manages its own installed plugin.

Use project instructions to supply keyboard conventions, budget limits, and approval rules. The Agentic Sprawl references apply when the project uses that tool. Browse the bundled [wireframe examples](plugin/skills/design-a-user-flow/examples/salt-patterns/README.md) or use PlantUML to render their sources.

## Use the skills with another agent

If your agent supports `SKILL.md` discovery, register [plugin/skills](plugin/skills) as a skills directory using that agent’s instructions. If the agent expects individual skill folders in its own directory, copy the folders you want, including their references and examples. Keep their names and directory structure. Refresh the agent’s skill list and ask it to use a skill by name. Refresh copied folders when you update this checkout.

For an agent with file access and no skill installer, open this checkout as its workspace and give it a prompt such as:

> Read `plugin/skills/design-a-user-flow/SKILL.md` and use it to design the sign-in flow. Open the references it calls for.

## Run the checks

Run `just ci` or `just check` to check packaged files and links and run the Python tests. The checks use Bash, Python 3, and uv. Use `just test -k NAME` for a focused pytest run or `just check-package` for the package checks alone.

To use a custom scratch directory, set `BUILD_SCRATCH_ROOT` to an existing writable directory in an ignored `.env.just` at the checkout root.

```dotenv
BUILD_SCRATCH_ROOT=/path/to/build-scratch
```

Each check creates a private temporary directory under that root and locks it while running. This requires `flock`. Without a configured root, checks use the normal temporary directory. `just clean` reclaims completed, marked runs for this project across checkouts sharing the root. It skips active runs. uv keeps its own dependency cache.

The test recipe opts in to the optional Agentic Builds plugin. From the checkout root, its hook suggests the equivalent `just test` command for direct pytest calls. For example, `just test -k 'diagram_handoff' -v` forwards the selector and verbosity flag. Contributors need only the recipe and its toolchain.

The initial extraction is recorded in [ADR 0001](docs/adr/0001-standalone-agentic-architecture.md).

## License

Agentic Architecture is licensed under the [Apache License 2.0](LICENSE).
