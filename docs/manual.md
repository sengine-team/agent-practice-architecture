---
kind: process
status: active
last_verified: 2026-12-12
---

# Agent Practice Architecture manual

This manual explains how to install the eleven Agent Practice Architecture skills in Claude Code, Codex, Grok, or Antigravity (`agy`), confirm that they loaded, and use them. It also covers updating, uninstalling, agents without a plugin installer, and the contributor checks.

## Before you install

Install the plugin from a clone of this repository on macOS, Linux, or inside a WSL distribution. Install your agent's CLI in the same environment, and make sure it is on your `PATH`. The installer stops with a message if it cannot find the CLI.

The installer needs Bash 4.2 or newer and Python 3.9 or newer. macOS ships an older Bash, so install a newer Bash and put it on `PATH`.

```sh
git clone https://github.com/sengine-team/agent-practice-architecture.git
cd agent-practice-architecture
```

Every agent gets the same eleven skills from `plugin/skills/`. Install all eleven together, because the skills link to each other and share reference files. Copying one skill folder on its own is not supported.

Run the installer from the checkout. With no arguments it registers every agent CLI it finds on `PATH`. `just install` forwards its arguments to `./install.sh`. A positional name such as `claude` still works, and the installer prints a reminder to use `--host`. The installer maintainers own that positional form. When support for positional hosts ends, the maintainers migrate remaining callers to `--host`, remove the parser branch, and update the tests and manual together.

## Install for Claude Code

Run the installer with `claude`:

```sh
./install.sh --host claude
```

The installer copies this checkout's marketplace files and `plugin/` directory into `agent-practices/agent-practice-architecture/current` under `$XDG_DATA_HOME` (or `~/.local/share` when that variable is unset). It points the `agent-practice-architecture-local` marketplace at that staged copy. When the marketplace already uses that path, it updates the marketplace. When the marketplace points somewhere else, it removes that entry and adds the staged copy at user scope. It then installs the plugin, or updates it when the plugin is already installed. Claude Code reads the staged copy, so run the installer again after you pull changes.

Confirm the install:

```sh
claude plugin list
claude plugin details agent-practice-architecture@agent-practice-architecture-local
```

The list shows `agent-practice-architecture@agent-practice-architecture-local` as enabled. The details command lists `Skills (11)` with all eleven names. In a new session, the skills appear with the `agent-practice-architecture:` prefix, such as `agent-practice-architecture:design-a-user-flow`.

## Install for Codex

Run the installer with `codex`:

```sh
./install.sh --host codex
```

The installer uses the same staged copy. It adds the `agent-practice-architecture-local` marketplace when Codex does not already have it, and replaces that marketplace when its root is a different directory. It then runs `codex plugin add agent-practice-architecture@agent-practice-architecture-local`. Codex copies the plugin into its cache for that marketplace. The manifest version is `0.2.0`.

If you set `CODEX_HOME`, Codex uses that folder instead of `~/.codex`. The folder must already exist, or Codex stops with `failed to resolve CODEX_HOME`.

Confirm the install:

```sh
codex plugin list --marketplace agent-practice-architecture-local
```

The plugin shows the status `installed, enabled` and version `0.2.0`.

## Install for Grok

Run the installer with `grok`:

```sh
./install.sh --host grok
```

The installer uninstalls every Grok entry whose name is `agent-practice-architecture`, then runs `grok plugin install` on the staged `plugin/` directory with `--trust`. A second run leaves one entry. Grok copies the plugin into `~/.grok/installed-plugins/plugin-<id>/`.

Confirm the install:

```sh
grok plugin list
grok plugin details agent-practice-architecture
```

The list shows a `plugin-<id>: agent-practice-architecture` entry with its local source path. The details command shows `agent-practice-architecture v0.2.0` and one skill folder.

## Install for Antigravity

Run the installer with `agy`:

```sh
./install.sh --host agy
```

The installer runs `agy plugin validate --strict` on the staged plugin, then `agy plugin install` on that directory. Antigravity copies the plugin into `~/.gemini/config/plugins/agent-practice-architecture/` and prints `skills : 11 installed` with the eleven names.

Confirm the install:

```sh
agy plugin list
```

The list shows `agent-practice-architecture (enabled, 0.2.0)` with `Components: 11 skills`.

## Confirm in a session

The CLI checks above show that the agent installed the plugin. To confirm that a session can use the skills, start a new session and ask:

> Which Agent Practice Architecture skills can you use? List their names.

The agent should name all eleven skills. If it names none, or says it has to search for them, the session did not load the plugin. Check that you started a new session after installing, then repeat the CLI check for your agent. Grok's CLI check reports one skill folder rather than eleven skill names, so this question is the clearest check for Grok.

## Update after pulling changes

Pull the new version first:

```sh
git pull
```

The agents read the staged copy, not the checkout you pulled. Run the same install command again. It publishes the new tree and refreshes each selected host. Start a new session afterwards. In an open Claude Code session you can run `/reload-plugins` after the installer finishes.

## Uninstall

Run `./install.sh --uninstall` to remove the registrations for every detected host. Add `--host claude` (or a comma-separated list) to remove one host and leave the others. Uninstalling all four hosts also deletes this repo's staged directory. It does not delete other directories under `agent-practices/`. The Claude and Codex commands remove this plugin's marketplace entry and leave the rest of those settings in place.

The installer runs these commands for the hosts you select:

| Agent | Commands |
| --- | --- |
| Claude Code | `claude plugin uninstall agent-practice-architecture@agent-practice-architecture-local`, then `claude plugin marketplace remove agent-practice-architecture-local` |
| Codex | `codex plugin remove agent-practice-architecture@agent-practice-architecture-local`, then `codex plugin marketplace remove agent-practice-architecture-local` |
| Grok | `grok plugin uninstall` for each installed entry of this plugin |
| Antigravity | `agy plugin uninstall agent-practice-architecture` |

## Use the skills with an agent that has no plugin installer

Any agent that can read files can use the skills. Choose one of two ways.

**If the agent discovers `SKILL.md` files**, point it at all eleven skills. Either register [plugin/skills](../plugin/skills) as a skills directory, following that agent's instructions, or copy all eleven skill folders into the agent's own skills directory:

- `decision-records`
- `design-a-user-flow`
- `design-data-evolution`
- `design-domain-states-and-boundaries`
- `design-module-boundaries`
- `design-programmatic-interfaces`
- `design-test-boundaries`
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
- Domain rules in a Functional Core with no I/O, I/O in an Imperative Shell, and one composition root that wires adapters.
- The secrets the owner hides, such as a storage format, and a deletion-test reason for each new module: keep it only when deleting it would spread complexity across callers.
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
| `install.sh: Install the <agent> CLI and make it available on PATH first.` | The installer could not find that CLI. Install it, or fix your `PATH`, in the environment where you run the installer. `--host all` stops before it copies files when any of the four CLIs is missing. |
| `install.sh: unknown host` or `unknown option`, exit code 2 | The arguments are not part of the usage line. `--host` accepts `auto`, `all`, `none`, a host name, or a comma-separated list. |
| Codex prints `failed to resolve CODEX_HOME` | `CODEX_HOME` names a folder that does not exist. Create it, or unset the variable. |
| An agent still uses old skill text after `git pull` | Run the installer again so it refreshes the staged copy, then start a new session. |

## Contribute to this repository

The checks need `just`, Bash 4.2 or later, Python 3.9 or later, the Antigravity CLI (`agy`), and `uv`. The lint and config tools are `shfmt`, `shellcheck`, `taplo`, `markdownlint-cli2`, and `yamllint`. [`mise.toml`](../mise.toml) pins their versions. Put `agent-practice-docs` and `agent-practice-sprawl` on your `PATH` for the docs and growth checks. Run these commands from the checkout.

| Command | What it does |
| --- | --- |
| `just ci` | Runs config format checks, shell and config lint, package checks, tests, docs, and growth checks. `just check` runs the same checks. |
| `just format-check-config` | Checks justfile and TOML formatting. |
| `just lint-config` | Lints tracked Markdown, TOML, and YAML files. |
| `just lint` | Checks `install.sh` and the scratch scripts with POSIX `shfmt` and `shellcheck`, and checks `scripts/install-main.bash`, `tests/test_install.bash`, `tests/install/*.bash`, `tests/native-install.bash`, and `plugin/tests/run.bash` as Bash. |
| `just test-native-install` | Set `NATIVE_HOST_PATH` to a PATH containing the four native CLIs and system utilities. The test creates a private HOME, checks duplicate cleanup, repeats installation from a moved checkout, and checks uninstall. It requires jq. |
| `just test -k NAME` | Runs the installer suite, then the pytest tests that match `NAME`. Other pytest options pass through, as in `just test -k 'diagram_handoff' -v`. |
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
