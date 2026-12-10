---
kind: process
status: active
last_verified: 2026-12-06
---

# Agent Practice Architecture manual

This manual explains how to install the eight Agent Practice Architecture skills in Claude Code, Codex, Grok, or Antigravity (`agy`), confirm that they loaded, and use them. It also covers updating, uninstalling, agents without a plugin installer, and the contributor checks.

## Before you install

Install the plugin from a clone of this repository on macOS, Linux, or inside a WSL distribution. Install your agent's CLI in the same environment, and make sure it is on your `PATH`. The installer stops with a message if it cannot find the CLI.

```sh
git clone https://github.com/sengine-team/agent-practice-architecture.git
cd agent-practice-architecture
```

Every agent gets the same eight skills from `plugin/skills/`. Install all eight together, because the skills link to each other and share reference files. Copying one skill folder on its own is not supported.

Run each installer command from the checkout. If you use `just`, `just install <agent>` runs the same installer.

## Install for Claude Code

Run the installer with `claude`:

```sh
sh ./install.sh claude
```

It runs `claude plugin install agent-practice-architecture --marketplace "$PWD"`. That adds a marketplace named `agent-practice-architecture-local` to your Claude Code user settings and installs the plugin at user scope. Claude Code reads the skills in place from this checkout's `plugin/` folder, so keep the checkout where it is.

Confirm the install:

```sh
claude plugin list
claude plugin details agent-practice-architecture@agent-practice-architecture-local
```

The list shows `agent-practice-architecture@agent-practice-architecture-local` as enabled. The details command lists `Skills (8)` with all eight names. In a new session, the skills appear with the `agent-practice-architecture:` prefix, such as `agent-practice-architecture:design-a-user-flow`.

## Install for Codex

Run the installer with `codex`:

```sh
sh ./install.sh codex
```

It runs two commands. `codex plugin marketplace add "$PWD"` adds the `agent-practice-architecture-local` marketplace to `~/.codex/config.toml`. Then `codex plugin add agent-practice-architecture@agent-practice-architecture-local` installs the plugin. Codex copies the plugin into `~/.codex/plugins/cache/agent-practice-architecture-local/agent-practice-architecture/0.2.0/`.

If you set `CODEX_HOME`, Codex uses that folder instead of `~/.codex`. The folder must already exist, or Codex stops with `failed to resolve CODEX_HOME`.

Confirm the install:

```sh
codex plugin list --marketplace agent-practice-architecture-local
```

The plugin shows the status `installed, enabled` and version `0.2.0`.

## Install for Grok

Run the installer with `grok`:

```sh
sh ./install.sh grok
```

It runs `grok plugin install "$PWD/plugin"`. Grok asks you to confirm that you trust the plugin. Without a terminal to ask in, Grok stops and prints the same command with `--trust` added. Run that command yourself if you trust this checkout. Grok copies the plugin into `~/.grok/installed-plugins/plugin-<id>/`.

Confirm the install:

```sh
grok plugin list
grok plugin details agent-practice-architecture
```

The list shows a `plugin-<id>: agent-practice-architecture` entry with its local source path. The details command shows `agent-practice-architecture v0.2.0` and one skill folder.

## Install for Antigravity

Run the installer with `agy`:

```sh
sh ./install.sh agy
```

It runs `agy plugin install "$PWD/plugin"`. Antigravity copies the plugin into `~/.gemini/config/plugins/agent-practice-architecture/` and prints `skills : 8 installed` with the eight names.

Confirm the install:

```sh
agy plugin list
```

The list shows `agent-practice-architecture (enabled, 0.2.0)` with `Components: 8 skills`.

## Confirm in a session

The CLI checks above show that the agent installed the plugin. To confirm that a session can use the skills, start a new session and ask:

> Which Agent Practice Architecture skills can you use? List their names.

The agent should name all eight skills. If it names none, or says it has to search for them, the session did not load the plugin. Check that you started a new session after installing, then repeat the CLI check for your agent. Grok's CLI check reports one skill folder rather than eight skill names, so this question is the clearest check for Grok.

## Update after pulling changes

Pull the new version first:

```sh
git pull
```

What comes next depends on the agent, because some agents read the checkout directly and others keep a copy.

| Agent | What to do after `git pull` |
| --- | --- |
| Claude Code | Nothing to reinstall. Claude Code reads the checkout in place. Start a new session, or run `/reload-plugins` in an open one. |
| Codex | Run `sh ./install.sh codex` again. It refreshes the cached copy. Then start a new session. |
| Grok | Run `grok plugin uninstall agent-practice-architecture`, then `sh ./install.sh grok`. `grok plugin update` does not refresh this local install: it reports the plugin as live and leaves the old copy in place. |
| Antigravity | Run `sh ./install.sh agy` again. It replaces the existing installation. |

## Uninstall

Each agent removes its own copy. Claude Code and Codex also keep the marketplace entry, which you can remove as a second step.

| Agent | Commands |
| --- | --- |
| Claude Code | `claude plugin uninstall agent-practice-architecture@agent-practice-architecture-local`, then `claude plugin marketplace remove agent-practice-architecture-local` |
| Codex | `codex plugin remove agent-practice-architecture@agent-practice-architecture-local`, then `codex plugin marketplace remove agent-practice-architecture-local` |
| Grok | `grok plugin uninstall agent-practice-architecture` |
| Antigravity | `agy plugin uninstall agent-practice-architecture` |

## Use the skills with an agent that has no plugin installer

Any agent that can read files can use the skills. Choose one of two ways.

**If the agent discovers `SKILL.md` files**, point it at all eight skills. Either register [plugin/skills](../plugin/skills) as a skills directory, following that agent's instructions, or copy all eight skill folders into the agent's own skills directory:

- `decision-records`
- `design-a-user-flow`
- `design-module-boundaries`
- `design-programmatic-interfaces`
- `refactor-into-modules`
- `scope-budget`
- `verify-user-flow`
- `work-within-a-module`

Keep the folder names unchanged, and copy them as a set. Several skills link into `design-a-user-flow/references/`, and module design links to the decision record and scope budget skills. A folder copied on its own has broken links. Refresh the agent's skill list, then ask for a skill by name. When you update this checkout, copy the folders again.

**If the agent has no skill discovery**, open this checkout as its workspace and name the file in your prompt:

> Read `plugin/skills/design-a-user-flow/SKILL.md` and use it to design the sign-in flow. Open the references it calls for.

## Worked example prompts

Ask for a skill by name, or describe the problem and let the agent choose. Each example below says what a good answer contains, so you can tell whether the skill was followed.

### Design a resumable import

> Use design-a-user-flow to design a resumable file import. Show what happens if the import stops halfway and the user reopens it. Include what we should check in the running app.

The agent should return:

- The goal, the entry points, and what the user sees when the import has finished.
- Each user action, with the operation that saves or reads data behind it.
- The keyboard path: where focus starts, how it moves, and where it returns.
- The failure and recovery states, including how a returning user finds the stopped import without remembering its ID.
- Acceptance checks that name a starting state, the steps, and the expected result, such as the saved file count and which item IDs must survive the resume.

If a picture would help, the agent lists what it must show. Agent Practice Diagramming, when installed, chooses the tool and draws it. The skill's own example is in “Find an interrupted import after relaunch” in [design-a-user-flow](../plugin/skills/design-a-user-flow/SKILL.md).

### Decide which module owns a rule

> Use design-module-boundaries. Both the CLI and the web handler validate order totals in their own way. Decide who should own that rule and how the callers move to it.

The agent should return:

- One owner for the rule and for the saved order state, and how other modules read that state.
- Each changed dependency, written as `consumer → contract it calls`, with any cycles or writes that bypass the owner.
- The callers that rely on the current behavior, and a migration order that keeps each one working.
- A test that exercises the owner through its public operation, with the expected outcomes.

The agent should also check for an earlier decision about this boundary with `decision-records`. If the change adds modules, it should bring in `scope-budget`.

### Budget a plan before approving it

> Use scope-budget on this plan before I approve it.

The agent should add a short budget to the plan. It lists each new responsibility, interface, and dependency, with its approximate size, the outcome it serves, and its first caller. It also lists what the plan removes and any temporary adapters, with the condition for removing them. If the project declares limits, the budget uses them. In a project that uses Agent Practice Sprawl, the agent also runs that tool's plan check.

## Set project conventions

The skills read your project's instructions, such as `AGENTS.md` or `CLAUDE.md`, for keyboard conventions, budget limits, and approval rules. Put those rules there rather than in the skills. The Agent Practice Sprawl references apply only when the project uses that tool. To get the pictures the design skills call for, install Agent Practice Diagramming.

## Fix common install problems

| Symptom | Cause and fix |
| --- | --- |
| `Install the <agent> CLI and make it available on PATH first.` | The installer could not find that CLI. Install it, or fix your `PATH`, in the environment where you run the installer. |
| `Usage: sh install.sh {claude\|codex\|grok\|agy}` | The installer takes exactly one agent name from that list. |
| Grok prints `To proceed, re-run with --trust` | Grok had no terminal to ask for trust. Run the printed command if you trust this checkout. |
| Codex prints `failed to resolve CODEX_HOME` | `CODEX_HOME` names a folder that does not exist. Create it, or unset the variable. |
| Codex, Grok, or Antigravity still uses old skill text after `git pull` | These agents keep a copy. Follow the update table above. |

## Contribute to this repository

The checks need `just`, Bash 4.2 or later, Python 3.9 or later, and `uv`. The lint and config tools are `shfmt`, `shellcheck`, `taplo`, `markdownlint-cli2`, and `yamllint`. [`mise.toml`](../mise.toml) pins their versions. Put `agent-practice-docs` and `agent-practice-sprawl` on your `PATH` for the docs and growth checks. Run these commands from the checkout.

| Command | What it does |
| --- | --- |
| `just ci` | Runs config format checks, shell and config lint, package checks, tests, docs, and growth checks. `just check` runs the same checks. |
| `just format-check-config` | Checks justfile and TOML formatting. |
| `just lint-config` | Lints tracked Markdown, TOML, and YAML files. |
| `just lint` | Checks the formatting of `install.sh`, the scripts in `scripts/` and `plugin/tests/run.bash` with `shfmt`, and checks them with `shellcheck`. |
| `just test -k NAME` | Runs only the pytest tests that match `NAME`. Other pytest options pass through, as in `just test -k 'diagram_handoff' -v`. |
| `just check-package` | Checks the packaged files and their links. |
| `just check-docs` | Rebuilds the Agent Practice Docs index and runs `agent-practice-docs check --strict`. |
| `just agent-practice-sprawl --format json` | Compares code growth with the Sprawl baseline and prints JSON. It never updates the baseline. |

### Use a scratch directory for checks

To keep check output on a separate disk, set `BUILD_SCRATCH_ROOT` to an existing writable directory. Put it in an ignored `.env.just` file at the checkout root:

```dotenv
BUILD_SCRATCH_ROOT=/path/to/build-scratch
```

Each check then creates a private temporary directory under that root and locks it while running. This needs a POSIX `sh`, util-linux `flock`, and GNU `rm` for cleanup. Without the setting, checks use the normal temporary directory.

`just clean` removes this project's completed, marked runs under the root, including runs from other checkouts that share it. It skips runs that are still active. `uv` keeps its own dependency cache.

`git worktree add` does not copy the ignored `.env.just`, so checks in a new worktree would use the normal temporary directory. Run `just install-worktree-hook` once per clone. It sets the `hook.build-scratch-env.command` and `hook.build-scratch-env.event` keys in the clone's git config, so each new worktree runs a `post-checkout` hook that copies `.env.just` from the main checkout. A git release without config-based hooks ignores those keys and copies nothing. The hook never overwrites an existing file and never fails a checkout. It skips the copy, with a message on stderr, when git does not ignore `.env.just` in the new worktree. `git worktree add --no-checkout` runs no hook, so copy the file by hand there.

### Optional Builds hook

The `test` recipe opts in to the optional Agent Practice Builds plugin. With that plugin installed, its hook suggests the matching `just test` command when you call `pytest` directly from the checkout root. Contributors need only the recipe and its tools, not the plugin.

## Decisions behind the plugin

- [ADR 0001](adr/0001-standalone-agentic-architecture.md) records why these skills ship as their own plugin.
- [ADR 0002](adr/0002-diagramming-owns-drawing.md) records why Architecture says when a picture helps and what it must show, while Diagramming chooses the tool and draws.
- [ADR 0003](adr/0003-one-copy-of-shared-skill-references.md) records why shared reference files live only in `design-a-user-flow/references/`, and why the skills must be installed together.
