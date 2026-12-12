---
kind: feature
status: active
last_verified: 2026-12-12
actors: [human, llm]
surfaces: [cli]
---

# Use the unified installer

## Sub-features

- `feat.install-help` (human, llm / cli) prints the host flags and exits zero.
- `feat.install-dry-run` (human, llm / cli) prints the plan and leaves the home directory unchanged.
- `feat.install-stage-only` (human, llm / cli) stages the plugin and skips host registration.
- `feat.install-positional` (human, llm / cli) still accepts a bare host name and tells you to use `--host`.

## How to get to it

Start in the checkout. Run these checks with a fresh, empty home directory and set `XDG_DATA_HOME` to an absolute path inside it.

`./install.sh` is the one entry for Claude Code, Codex, Grok, and Antigravity. [Install the eleven skills in Codex](install-skills.md) continues from a successful Codex registration. The [manual](../manual.md) lists each host's commands.

## Driving it

1. Run `./install.sh --help`. The text names `--host` and the command exits zero.
2. From a directory outside the checkout, run that checkout's `install.sh --dry-run --host none` with a private home. The output contains `dry-run: skip host registration`. Check that `$XDG_DATA_HOME/agent-practices` is still absent.
3. Run `./install.sh --host none` with that same private home. It prints `Staged plugin:` and `Host registration skipped.`, and the staged plugin directory exists.
4. If `claude` is on `PATH`, run `./install.sh --dry-run claude`. Check that it exits zero, prints the Claude registration plan, and writes this warning to standard error: `positional host is deprecated; use --host claude`.

## Gotchas

`--host all` stops before it copies files when any of the four CLIs is missing.

The installer maintainers own the positional alias and its [removal plan](../manual.md#before-you-install).

`--host none` does not register a host. It does publish the staged copy.
