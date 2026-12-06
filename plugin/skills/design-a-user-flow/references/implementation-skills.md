---
title: Implementation skills to load
kind: process
status: active
---

# Implementation skills to load

The design and verification skills end at a handoff. Load the skill that matches the code being changed, then follow the repository's own gates. When the change adds or edits visible strings or styling, also follow [interface wording and decoration](ui-copy-and-decoration.md). When a listed skill is not installed, use the repository's guidance for that language or platform.

| Work | Skill |
| --- | --- |
| TypeScript edits | `writing-typescript:writing-typescript` |
| React components, hooks, routes, or component tests | `writing-typescript:writing-react` |
| TypeScript URL state, server data, shared client state, jobs, retries, or synchronization | `writing-typescript:writing-app-state` |
| Python, including public bindings and tests | `writing-python:writing-python` |
| Rust, including public bindings and tests | `writing-rust:writing-rust` |
| C++ | `writing-cpp:writing-cpp` |
| Bash | `writing-bash:writing-bash` |
| POSIX shell | `writing-posix-shell:writing-posix-shell` |
| Implementation tests | `superpowers:test-driven-development` |
| A task that calls for an isolated workspace | `superpowers:using-git-worktrees`. A worktree separates edits; run the structural checks in that workspace as well. |
| Mobile and other native platforms | The repository's platform guidance, supported input conventions, and device or simulator test setup |

For a command-line interface, use the project's CLI conventions for arguments, help, prompts, setting precedence, streams, and exit status. Use the language's guidance for parser and output APIs.

For terminal programs, also follow the target's key, output, and GUI test conventions where they apply.
