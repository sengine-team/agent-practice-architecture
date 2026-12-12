---
kind: process
status: active
last_verified: 2026-12-12
---

# Architecture plugin features

## Coverage

This feature map covers the unified installer, the four cross-language contracts, and the Codex walkthrough from installation through design and verification.

Runtime replay is Unrun because this repository has no import application or fixture.

| Feature | Operator outcome | Actors | Surfaces |
| --- | --- | --- | --- |
| [Install the skills](install-skills.md) | Confirm Codex installed and enabled the eleven-skill bundle. | human, llm | cli |
| [Use the unified installer](install-contract.md) | Stage this checkout, preview a host plan, or skip registration. | human, llm | cli |
| [Apply the four cross-language contracts](cross-language-contracts.md) | Record race, compatibility, removal, and coexistence rules in the skill that owns each one. | human, llm | skill |
| [Request an import design](design-import.md) | Hand the implementer a recovery path and acceptance checks. | human, llm | skill |
| [Verify the import](verify-import.md) | Replay the accepted design and report observed outcomes. | human, llm | skill |

The [manual](../manual.md) covers other hosts, manual installation, updates and removal. The [skill list](../../README.md#which-skill-to-use) names all eleven skills. Nine of them sit outside this walkthrough.
