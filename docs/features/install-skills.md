---
kind: feature
status: active
last_verified: 2026-12-12
actors: [human, llm]
surfaces: [cli]
---

# Install the eleven skills in Codex

## Sub-features

- `feat.install-bundle` (human, llm / cli) installs the full set from a local checkout.
- `feat.confirm-bundle` (human, llm / cli) checks the enabled plugin and its installed skills.

## How to get to it

Open a shell in the checkout with the Codex CLI on PATH. The [unified installer](install-contract.md) is the same `./install.sh` entry for every host.

For an isolated installation, use the [verification skill](../../.agents/skills/verify-app/SKILL.md).

## Driving it

1. Run `./install.sh --host codex`. A successful install stages the plugin, prints `Staged plugin:` and that directory, and exits zero.
2. Run `codex plugin list --marketplace agent-practice-architecture-local`. Find the architecture plugin and its `installed, enabled` status.
3. In the printed plugin root, check the eleven skill directories against the names under “Which skill to use” in the [quick start](../../README.md). Each has a readable SKILL.md.
4. To use a skill, start a new session with that profile and name it in your request.

## Gotchas

Create the isolated Codex profile before installation and use the same profile for the list command.

Keep the bundle together so the skills can follow their shared references.

The [manual](../manual.md) gives separate install and confirmation commands for Claude Code, Grok and Antigravity.
