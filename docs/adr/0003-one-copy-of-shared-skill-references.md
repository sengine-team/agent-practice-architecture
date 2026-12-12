---
kind: decision
status: accepted
date: 2026-12-01
---

# Shared skill references live in one skill

## Context and problem

Each skill folder carried its own copy of every reference it linked, so a folder copied on its own still worked. That left 22 byte-identical files across six skills: the implementation-skills list in six folders, the worked example in four, the drawing and Salt references in three, and the keyboard, UI pattern and component-system references in two. A fix to one copy had to be repeated in every other, and `agent-practice-sprawl doc-sprawl` reported seven duplicate groups.

Folder-by-folder self-containment is no longer the install model. The manual tells users to install all eleven skill folders together, the plugin always ships the whole `plugin/skills` directory, and skills already link across folders, such as `../design-a-user-flow/SKILL.md#hand-off-the-design`.

## Considered options

- Keep a copy in each skill that links it, and add a check that the copies stay identical.
- Keep one copy in the skill that owns the topic, and have other skills link to it with a relative path.

## Decision outcome

Each shared reference has one copy, in `design-a-user-flow/references/`. That skill owns the user-flow, keyboard, UI pattern, component-system, drawing and worked-example topics. It also holds the implementation-skills list, because the README already links that copy. Other skills link to it, for example `../design-a-user-flow/references/drawing-designs.md`. The Salt reference has since moved to Agent Practice Diagramming under decision 0002.

The cost is that a skill folder copied on its own loses its shared references. Its links to them break until the rest of the skills are installed beside it.

`plugin/tests/run.bash` fails if a reference file name appears in more than one skill. Its link checker also fails if a relative link, or the heading anchor of a link to another file, does not resolve. `just check-package` runs it, and `just check` runs that.
