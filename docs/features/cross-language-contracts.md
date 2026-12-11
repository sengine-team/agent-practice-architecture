---
kind: feature
status: active
last_verified: 2026-12-11
actors: [human, llm]
surfaces: [skill]
---

# Apply the four cross-language contracts

## Sub-features

- `feat.contract-race` (human, llm / skill) rejects a check followed by a separate write. The owner uses an atomic update, compare-and-set on the revision, a unique constraint, or a single writer. A derived cache, index, or view is not an input to a write.
- `feat.contract-compatibility` (human, llm / skill) treats a change as compatible only when old inputs stay legal and old promises still hold.
- `feat.contract-removal` (human, llm / skill) names an owner who edits the callers, marks the old path with the language's deprecation attribute so every use warns, and includes a delete step.
- `feat.contract-coexistence` (human, llm / skill) keeps a new field and an unrelated edit when two versions run together.

## How to get to it

Open the owning skill. Each contract is in that skill's instructions, and the same words apply in every language.

| Contract | Skill |
| --- | --- |
| Race | [design-module-boundaries](../../plugin/skills/design-module-boundaries/SKILL.md) |
| Compatibility | [design-programmatic-interfaces](../../plugin/skills/design-programmatic-interfaces/SKILL.md) |
| Removal | [refactor-into-modules](../../plugin/skills/refactor-into-modules/SKILL.md) |
| Coexistence | [work-within-a-module](../../plugin/skills/work-within-a-module/SKILL.md) |

## Driving it

1. In `design-module-boundaries`, confirm that a check followed by a separate write is a race. The owner uses an atomic update, compare-and-set on the revision, a unique constraint, or a single writer. A derived cache, index, or view is not an input to a write. When writers can compete, the test uses the real store and expects exactly one update.
2. In `design-programmatic-interfaces`, confirm a change is compatible only when every previously legal input stays legal and every promised effect on those inputs still holds.
3. In `refactor-into-modules`, confirm a removal names an owner who edits the callers, marks the old path with the language's deprecation attribute so every use warns, and includes a delete step.
4. In `work-within-a-module`, confirm the coexistence sequence. A v2 write, then a v1 edit of an unrelated field, then a v2 read keeps both changes. The old writer may reject before writing instead. Read-modify-write preserves unknown fields.

## Gotchas

A stated promise binds even when no test covers it.

These checks are the same for Bash, Python, Rust, and TypeScript. The language skill implements them. It does not replace them.

The installer's positional host name is one removal under this contract. Its owner and delete step are in the [manual](../manual.md).
