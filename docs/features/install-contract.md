---
kind: feature
status: active
last_verified: 2026-12-11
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

Open a shell in the checkout. Use a private `HOME` and `XDG_DATA_HOME` when you do not want to change the host you are using.

`./install.sh` is the one entry for Claude Code, Codex, Grok, and Antigravity. [Install the eight skills in Codex](install-skills.md) continues from a successful Codex registration. The [manual](../manual.md) lists each host's commands.

## Driving it

1. Run `./install.sh --help`. The text names `--host` and the command exits zero.
2. From a directory outside the checkout, run that checkout's `install.sh --dry-run --host none` with a private home. The output contains `dry-run: skip host registration`. The private home gains no `agent-practices` directory.
3. Run `./install.sh --host none` with that same private home. It prints `Staged plugin:` and `Host registration skipped.`, and the staged plugin directory exists.
4. Run `./install.sh claude` only in a private home whose `PATH` can see `claude`. Standard error contains `positional host is deprecated; use --host claude`.

## Gotchas

`--host all` stops before it copies files when any of the four CLIs is missing.

A positional host name is a deprecated alias. The installer maintainers own it. Delete it in the change that removes the manual sentence and the tests that still pass a bare host name.

`--host none` does not register a host. It does publish the staged copy.
