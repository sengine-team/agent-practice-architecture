---
name: design-data-evolution
description: Use when persisted data, stored bytes, schema, or deserialization changes, including older records that must still load, dual-running readers and writers, or a migration that could drop fields.
---
<!-- agent-practice-docs: ignore -->

# Design data evolution

Keep stored data readable across versions. Name the schema invariants, migrate with expand-and-contract, keep golden persistence fixtures from earlier versions, and deserialize older bytes without dropping unknown fields.

Use `design-module-boundaries` for who owns the stored state. Use `design-domain-states-and-boundaries` when a stored record also has a lifecycle. Use `work-within-a-module` when old and new writers must coexist on the same records.

| Decision | What to record |
| --- | --- |
| Schema invariants | Name the facts that stay true in every supported version: required fields, identity, revision, and which absences are legal. A new field is optional until every reader understands it. |
| Expand-and-contract | Expand first: add the new field or path, and teach readers to accept both shapes. Dual-write or dual-read while both versions run. Contract only after old readers and writers are gone. Each step keeps current callers working. |
| Golden persistence fixtures | Keep saved bytes or files from each supported older version. A current reader loads each fixture and retains its content, identity, and revision. A fixture that only the new writer can produce does not prove old data still loads. |
| Backward-compatible deserialization | Older records still load. Missing optional fields take the specified default. Unknown fields are preserved on read-modify-write, or the write is rejected before state changes. A closed enum gains an unknown arm before a new variant is written. |

## Adding a camera field to a saved drawing

Version 1 drawings have no camera. Expand: version 2 writers store `camera`, and version 2 readers treat a missing camera as the specified default frame. Keep a golden version 1 drawing. The current reader opens it, keeps the stroke IDs, and supplies the default camera. A version 1 writer that edits an unrelated field must preserve `camera` if it is present, or reject the write. Contract: remove the default only after no version 1 reader remains.

## Hand off the design

Leave the implementer the invariants, the expand and contract steps, the golden fixtures, and the deserialization rules for missing and unknown fields. Return those checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Use `design-test-boundaries` for the fixture and coexistence tests. Load the implementation skill from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
