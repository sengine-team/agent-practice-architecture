---
kind: architecture
status: active
last_verified: 2026-12-15
---

# How Agent Practice Architecture fits together

Agent Practice Architecture is one agent plugin: eleven skills in [`plugin/skills/`](../plugin/skills), each a `SKILL.md` file an agent loads by name. The skills decide what a change should do and which module owns it. They also cover domain states, stored data, honest tests, growth, and verification. Companion plugins do the drawing, the measuring and the coding. The four pictures below answer the questions a new user or contributor asks first.

## Agent Index

- **Kind:** architecture
- **Status:** active
- **Read when:** learning how the plugin, its skills, its installer and its checks fit together, or before changing a skill handoff or a check.
- **Search terms:** architecture, context diagram, skill handoffs, install path, just ci, gate, companion plugins.

## What the plugin does itself and what it hands to companions

The plugin decides what a design needs. It hands drawing, structural limits, prior decisions and implementation to companion plugins, each installed separately. For example, Architecture decides when a picture helps and what it must show; Agent Practice Diagramming chooses the tool, draws and renders it ([ADR 0002](adr/0002-diagramming-owns-drawing.md)). The Sprawl and Docs handoffs apply only when the target project uses those tools. Agent Practice Builds matters only to contributors to this repository.

![C4 context picture: a person asks an agent CLI for a skill; the CLI loads the plugin; the plugin reads the target project and hands work to Diagramming, Sprawl, Docs and Writing Code; Builds suggests just test to the CLI](diagrams/context.svg)

Source: [diagrams/context.puml](diagrams/context.puml), with names from [diagrams/names.puml](diagrams/names.puml).

## Which skill sends the agent to which, and where results go

`design-module-boundaries` is a hub that many other skills call. Before changing an established boundary, it sends the agent to `decision-records`. When a change adds modules or other scope, it uses `scope-budget`. When the plan names states, trust-boundary parsing, multi-step partial failure, or async handoffs across timers, queues, files, shared stores, or actors, it uses `design-domain-states-and-boundaries`. When persisted schema or stored bytes change, it uses `design-data-evolution`. When deciding what tests may fake and which contracts they share, it uses `design-test-boundaries`. When an operation gains or changes a programmatic caller, it uses `design-programmatic-interfaces`. When an existing working prototype needs these boundaries introduced incrementally, it uses `refactor-into-modules`. It uses `work-within-a-module` to apply those boundaries during implementation.

Eight skills return their output to the active design or plan. That plan is a spec, an implementation plan, or the standalone output. Those skills are `design-a-user-flow`, `design-programmatic-interfaces`, `design-module-boundaries`, `design-domain-states-and-boundaries`, `design-data-evolution`, `design-test-boundaries`, `scope-budget` and `decision-records`. The other three report evidence or a finished patch instead.

Each solid arrow is a "use this skill" sentence in the skill it starts from. Each dashed arrow is a skill's "hand off the design" or "return to the active design or plan" step. `scope-budget` and `decision-records` name no other skill in this plugin.

![Skill handoff picture: arrows between the eleven skills, labelled with the condition for each handoff, and dashed arrows from eight skills to the active design or plan](diagrams/skill-handoffs.svg)

Source: [diagrams/skill-handoffs.puml](diagrams/skill-handoffs.puml). Open the SVG on its own to read the labels at full size.

## What the installer runs for each agent

[`install.sh`](../install.sh) is the POSIX entry for [`scripts/install-main.bash`](../scripts/install-main.bash). It stages the marketplace files and `plugin/` under `$XDG_DATA_HOME/agent-practices/agent-practice-architecture/current`, then registers that copy. `--host auto` uses every installed CLI. `--host all` stops before copying files if any of the four CLIs is missing. `--host none` stages the copy and skips registration. `--dry-run` prints the plan and changes nothing. `--uninstall` removes this plugin's registrations. A positional host name is a deprecated alias for `--host`. `just install` forwards its arguments to the script.

Claude updates its marketplace when the path already matches, and replaces it when the path differs. Codex replaces its marketplace only when the root differs, then adds the plugin. Grok uninstalls every entry named `agent-practice-architecture` before installing the staged plugin with `--trust`. Antigravity validates the staged plugin with `agy plugin validate --strict`, then installs it. If hashing or replacing the `current` link fails, the installer exits and leaves an existing `current` link unchanged.

![Install activity: install.sh checks the requested CLIs, stages the plugin under the user data directory, then updates or replaces each host registration](diagrams/install.svg)

Source: [diagrams/install.puml](diagrams/install.puml).

## What `just ci` checks before a change lands

`just ci` runs the seven checks in [`just check`](../justfile) in order and stops at the first failure. It starts by checking justfile and TOML formatting, then lints shell scripts with `shfmt` and `shellcheck` and lints Markdown, TOML, and YAML. The package check covers the shipped skills. The test recipe runs [`tests/test_install.bash`](../tests/test_install.bash), then pytest. Agent Practice Docs checks the indexed Markdown, including this page. Agent Practice Sprawl compares growth with the recorded baseline and the module budgets in [`agent-practice-sprawl.toml`](../agent-practice-sprawl.toml) without updating the baseline.

The package check and pytest run inside [`scripts/with-build-scratch`](../scripts/with-build-scratch), which gives each run a private, locked temporary directory when `BUILD_SCRATCH_ROOT` is set. The [manual](manual.md) covers the toolchain and the scratch setting. The [feature map](features/README.md) lists the install, design, and contract checks a person can run. The [surface charter format](surface-charters.md) shows how a repository records the conventions of a CLI, web UI, API or MCP server.

![Just ci runs format-check-config, lint, lint-config, check-package, test, check-docs, and agent-practice-sprawl in order. Each step points to the files it checks.](diagrams/gate.svg)

Source: [diagrams/gate.puml](diagrams/gate.puml).

## Updating the pictures

Edit the `.puml` source, then render it from `docs/diagrams/` with `plantuml -tsvg <file>.puml` and commit both files. Each source starts with the question it answers and the files its claims come from. The [diagram index](diagrams/README.md) lists every picture.
