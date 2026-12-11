---
kind: process
status: active
last_verified: 2026-12-11
---

# Architecture plugin features

## Coverage

This feature map is partial. It follows the Codex quick start from installation through design and verification.

Runtime replay is Unrun because this repository has no import application or fixture.

| Feature | Operator outcome | Actors | Surfaces |
| --- | --- | --- | --- |
| [Install the skills](install-skills.md) | Confirm Codex installed and enabled the eight-skill bundle. | human, llm | cli |
| [Request an import design](design-import.md) | Hand the implementer a recovery path and acceptance checks. | human, llm | skill |
| [Verify the import](verify-import.md) | Replay the accepted design and report observed outcomes. | human, llm | skill |

The [manual](../manual.md) covers other hosts, manual installation, updates and removal. The [skill list](../../README.md#which-skill-to-use) covers the six architecture skills outside this walkthrough.
