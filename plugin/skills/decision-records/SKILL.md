---
name: decision-records
description: Use when asked to document or revisit an architecture decision, or when a lasting choice about interfaces, ownership, dependencies, or operating constraints has a rationale future maintainers could easily miss.
---

<!-- agent-practice-docs: ignore -->

# Decision records

Ask what a future maintainer might reasonably change, and what they would need to know before doing so. A record earns its place when the answer could change their judgment.

## Check prior decisions

Before reopening a choice or writing a record, use `agent-practice-docs:using-agent-practice-docs` in a project that uses Agent Practice Docs. Search for the affected responsibility or constraint and read the relevant decision and any successor. Check its status and whether the original constraint still applies. Otherwise, look in the project's decision log, ADRs, or linked design docs.

Bring the applicable decision and its source back to the active design or plan. Reuse its rationale where it still applies. If the choice needs revisiting, explain what changed in that same workflow.

## Decide where the reason belongs

- **Routine change.** A rename, bug fix, version bump, or implementation of an agreed design usually belongs in the commit, PR, or release notes. If that answers the maintainer’s question, finish there.
- **Local constraint.** If someone needs the reason while editing one function, recipe, or interface, put a sentence beside it or in its existing documentation. Link to an existing explanation when one already covers the choice.
- **Architectural trade-off.** Write a short record when a choice affects several parts of the system, a public promise, or a costly commitment, and its rationale would otherwise be hard to recover. For example, an installer reveals *where* an agent hook lives. It cannot tell a maintainer *why* contributors must be able to opt out.

Honor a request to skip documentation. If the repository requires a record for this particular change, surface that requirement and resolve the conflict with the owner. A request for advice or a comparison of options is ordinarily answered in the conversation. When the owner requests a written proposal, label its status accurately.

## Write what would help someone reconsider

Start with the choice. Describe the constraint that made it matter, the credible alternative people actually considered, and the cost they accepted. Include a condition for revisiting the choice when the discussion establishes one. Use evidence from the discussion, code or linked proposal. If the reason is unknown, ask or leave it open. A merged change alone tells you what shipped.

Keep one home for the explanation. Use the repo’s existing decision format or the [short template and example](references/adr-template.md). A paragraph can be enough. A plan can link to the record for rationale and keep the implementation steps in the plan.

When circumstances change, explain the new choice and what changed. Preserve the original reasoning and point readers from the old record to its successor. A replacement and its rejected alternative normally fit in one new record. Follow explicit project requirements for proposed charter changes or separately guarded rejections. The template includes the fields Agent Practice Sprawl checks in those cases.

Before finishing, read the record as someone tempted to choose differently. Could they tell why the original choice made sense and whether its reason still holds?
