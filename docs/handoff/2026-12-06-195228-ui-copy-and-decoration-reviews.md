---
kind: handoff
status: "active"
created: "2026-12-06"
created_at: "2026-12-06T19:52:28Z"
owner: "agent:claude"
branch: main
scope: ui-copy-and-decoration
worktree: /mnt/work/projects/agent-practice-architecture
base_commit: 798d5dd3ca35c8653e563847f27e46c291f885a0
supersedes: ""
handoff_reason: agent_switch
host: claude-code
---

# Handoff: interface wording and decoration guidance

## Goal

Add guidance from the "LLM UI Smells" gist to Agent Practice Architecture so agents that design, build, and verify interfaces avoid leaked prompt text, invented values, needless badges, and decoration. Source: <https://gist.github.com/birep/bb865b2799d3f86d55fde62d7911afbb>

## Done

- Commit `49aa987`, refined in `798d5dd` and fast-forwarded onto `main` (branch `ui-copy-and-decoration` deleted; not yet pushed):
  - New shared reference `plugin/skills/design-a-user-flow/references/ui-copy-and-decoration.md`.
  - `design-a-user-flow/SKILL.md` step 2 links it; its handoff paragraph points the implementer to it.
  - `references/implementation-skills.md` points to it for changes with visible strings or styling.
  - `verify-user-flow/SKILL.md` has a conditional record row, "Wording and decoration, when visible strings or styling changed", recorded as expert inspection.
  - `plugin/tests/run.bash` requires the new file.
  - Follow-up audit (`798d5dd`) aligned `#checks-to-record` with the prose exceptions: decision-relevant build facts in `Leaked text`, context-clear disabled controls in `Hints and disabled controls` (matching `design-a-user-flow`'s `Move earlier` example), and `help text`, user data, and interactive accessible names in `Emoji`.
- `just check` passes on `main`: 0 fail, 2 pre-existing warnings.
- Four independent reviews of the placement and the draft, summarized below, plus a second-pass audit against the raw pane transcripts.
- Closed the three finished reviewer tabs in Herdr workspace `w9R` (`ui-smells-cx`, `ui-smells-gx`, `ui-smells-cl`).
- Fixed the `grok` shim fallback recursion: removed the orphaned `npm:@xai-official/grok@1.0.77` mise install and the `node/26.8.2` global `@xai-official/grok` workaround package, then ran `mise reshim`. `grok` now resolves through `~/.local/state/omarchy/agent-accounts/bin/grok` directly to `/usr/bin/grok` (`grok-cli 1.0.100-1`).

## Not yet done

- Owner decision: push `main` to `origin/main` when ready.
- Optional: the gist's "Real services, no mocks" example is about wording in code and tests. It was left out here; it would belong in the language skills under `agent-practice-writing-code`.

## Failed approaches

- `herdr agent start ... --kind grok` timed out: the `grok` command loops through a mise shim. Worked around by running grok in the pane with `~/.local/share/mise/installs/node/26.8.2/bin` first on PATH.

## Key decisions

### Placement

A reference under `design-a-user-flow`, not a new skill and not `writing-react`, because the advice is stack-neutral and the user-flow skills already own how a screen looks and reads. ADR 0003 requires one copy of shared references, kept in `design-a-user-flow`.

Kept as a separate file instead of folding into `ui-patterns.md`. Codex and Gemini preferred folding; Gemini assumed about 25 lines, but the rules run about 50, which would nearly double `ui-patterns.md` (62 lines). Grok and Fable, who saw the draft, preferred the separate file.

### Reviewer synthesis

All four agreed: Architecture is the right plugin; cut the gist's training-cause section, film quote, profanity, and palette bans (smells 4 and 8); keep leaked text (smell 2), literal copy (smell 7), badge discipline (smell 3), decorative labels (smell 1), and nested containers (smell 5).

- **Codex, GPT-6.2 Astra medium:** fold into `ui-patterns.md`. The badge rule was too strict: a steady "Saved" answers a real question; "Files stay on this device" belongs beside a file chooser when it affects the decision; an emoji can be the content, as in a reaction picker. Separate design judgment from reproducible failures; discoverability claims already have a participant test in `verify-user-flow`.
- **Gemini 4 Carbon medium:** fold into `ui-patterns.md`. Only some items are crisp pass/fail; tone and density are judgment. Queue state is fine when paired with the next action. Missed: rules must reach the implementer, CLI and TUI surfaces, overlap with reduced-motion and screen-reader checks, and "Real services, no mocks" is not UI copy.
- **Grok 4.7 medium:** keep the separate file. Add a conditional row to the `verify-user-flow` record list; record copy checks as expert inspection, not replay; point `implementation-skills.md` at the rules. Smaller: CLI needs an Unrun path, "main area visibly larger" is judgment, animated badges should honor reduced motion.
- **Claude Fable 5.2 medium:** keep the separate file. Compare visible strings against the task brief; "Ready in about 2 minutes" invents an estimate; "one heading" should be "one title"; drop the absolute nested-card and "visibly larger" checks. Missed: implementer handoff, a `when` condition on the checks, CLI scope, invented numbers such as "37 UNITS", and less obvious strings (titles, empty states, placeholders, tooltips, errors).

### How the feedback was applied

- Five pass/fail inspection checks only: leaked text, real values, hints and disabled controls, status marks, emoji. Container density, layout proportion, and tone are review notes.
- Wording rules cover CLI help and output; badge, container, and style rules are Unrun for a plain CLI.
- Status rule allows a steady confirmation that answers a real question, and animated marks honor reduced motion.
- Visual style falls back to the platform convention in `ui-patterns.md`, not "pick an accent".
- Pointers added in the implementer handoff and `implementation-skills.md`.

## Current state

`main` includes `49aa987`, `798d5dd`, and this updated handoff, ahead of `origin/main` (`cfe61ef`). Working tree clean; temporary branch `ui-copy-and-decoration` removed.

## Pointers

- `plugin/skills/design-a-user-flow/references/ui-copy-and-decoration.md`
- `plugin/skills/design-a-user-flow/SKILL.md`
- `plugin/skills/design-a-user-flow/references/implementation-skills.md`
- `plugin/skills/design-a-user-flow/references/ui-patterns.md`
- `plugin/skills/verify-user-flow/SKILL.md`
- `plugin/tests/run.bash`
- `docs/adr/0003-one-copy-of-shared-skill-references.md`

## Resume steps

1. Run `git -C /mnt/work/projects/agent-practice-architecture status --short --branch` to review local commits ahead of `origin/main`.
2. Push `main` to `origin/main` once the owner approves, and re-install the plugin into active agent CLIs (`just install <agent>`) if desired.

## Setup & warnings

- `grok` launcher recursion is resolved (`grok --version` -> `grok 1.0.100`).
- Herdr workspace for this project is `w9R`.
