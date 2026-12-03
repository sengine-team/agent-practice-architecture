---
kind: handoff
status: "active"
created: "2026-12-03"
created_at: "2026-12-03T13:08:17Z"
owner: "agent:claude"
branch: main
scope: install-and-cleanup
worktree: /mnt/work/projects/agent-practice-architecture
base_commit: 2339f211ca899e6c7e06ba52eda00e14b99a43b9
supersedes: ""
handoff_reason: user_requested
host: claude-code
---

# Handoff: repo cleanup and install of 2339f21

## Goal

Report repo status, run a docs cleanup and a git cleanup, then install this checkout for every agent host.

## Done

- Git cleanup: removed the merged worktree `/mnt/work/projects/.worktrees/batch09-agentic-architecture` and deleted the merged branches `migration/agentic-docs-batch09` and `architecture-diagram-scope` with `git branch -d`. Only `main` remains. No stashes.
- Docs cleanup: `agent-practice-docs check` reported only two advisory orphans, `AGENT-PRACTICE-DOCS.md` and `CLAUDE.md`. Both are root files and were left as they are. Nothing else needed a mechanical fix.
- Install of 0.2.0 from `main` at `2339f21` for all four hosts, each checked with its list or details command:
  - Antigravity: `just install agy` worked.
  - Claude Code and Codex: `install.sh` failed because the marketplace `agent-practice-architecture-local` already pointed at an older snapshot. A new `git archive` snapshot was made under `host-providers`, the old marketplace was removed, and the new snapshot was added and installed.
  - Grok: installed from the new snapshot with `--trust` as `plugin-29fda3fd`. Only one copy is installed.
- Shared fact written: `agent-practice-architecture-install-2339f21`.

## Not yet done

- Offered, not answered: make `install.sh` handle a marketplace that already points at another source. No code was changed for this.
- The old snapshot `f488ca88a6994d544e21c205f2b5119b8cbb5df2` is still on disk for rollback. Nothing loads it. Delete it only with the owner's go-ahead.

## Failed approaches

- `grok plugin uninstall plugin-<id>` is refused; it takes only the plugin name. With two copies sharing a name, `grok plugin uninstall <name>` removes the newest one first. Removing both and installing once worked.

## Key decisions

- Claude, Codex and Grok keep loading from a pinned snapshot under `host-providers`, matching how the other Agent Practices products are installed, rather than from the live checkout.

## Current state

- `main` is clean and matches `origin/main` at `2339f21`, apart from this handoff commit, which is not pushed.
- No unfinished work, no other branches, no extra worktrees.

## Pointers

- `~/.local/share/agent-practices/host-providers/agent-practice-architecture/2339f211ca899e6c7e06ba52eda00e14b99a43b9`
- `~/.local/share/agent-practices/host-providers/agent-practice-architecture/f488ca88a6994d544e21c205f2b5119b8cbb5df2`
- `install.sh`
- `docs/manual.md`

## Resume steps

1. Ask the owner whether `install.sh` should replace a marketplace that points at another source.
2. If yes, change `install.sh` and `docs/manual.md` together, then run `just check`.

## Setup & warnings

- A new agent session is needed to load the reinstalled skills.
- Reinstalling Claude or Codex with `install.sh` fails while the marketplace points at a snapshot. Remove the marketplace first.
