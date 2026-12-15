---
name: refactor-into-modules
description: Use when a working prototype or tangled code needs incremental refactoring into modules because workflows, rules, state, or side effects have unclear ownership.
---
<!-- agent-practice-docs: ignore -->

# Refactor into modules

Move one cohesive responsibility at a time behind a boundary that can be tested through a public operation. Plan its source directory and matching test module before moving code. Preserve the existing entry points and observable behavior while callers move. For a project using Agent Practice Sprawl, see [Agent Practice Sprawl refactoring checks](references/sprawl-refactoring.md).

1. **Pick the target.** Start from a real change blocked by coupling, repeated changes across files, or findings from the project's structural checks. Run `scripts/rank_hotspots.py` to rank tracked files by single-pass git churn times complexity or size, and verify `agent-practice-sprawl.toml` has no overlapping module globs. Confirm the target against the actual workflow.

   ```sh
   python3 scripts/rank_hotspots.py --since 6.months --top 20
   ```

   Use `--metric complexity|size|combined` to switch scoring, `--module <name>` to narrow to one module, `--measure-json <path>` to feed `agent-practice-sprawl measure --json` complexity counts, and `--format json` for structured output. The command exits `1` when `agent-practice-sprawl.toml` contains overlapping module globs; pass `--allow-overlaps` only while viewing rankings to plan an overlap fix.
2. **Trace a real workflow.** Start at its shipped entry points. Record each state write, transaction or commit point, external effect, error, and retry. Include configuration and older persisted data where relevant. Identify the specific coupling that makes the next change difficult.
3. **Capture behavior before moving it.** Run existing checks and add focused characterization where they are missing. Cover the normal path and the failure modes the seam touches, including partial effects, retries, inputs, outputs, and ordering. Use the real caller entry points where practical. Record known defects and agree separately on intentional behavior changes.
4. **Choose a seam and plan the destination.** Use `design-module-boundaries` to record the owner, invariant, allowed dependency edges, and smallest contract for the next slice. Split by the rules and state that change together. Use an existing abstraction when it fits. Extracting a helper is enough when it solves the coupling. Add a module or adapter when it gives the responsibility a useful boundary. Apply the deletion test to each new module and write the answer in the plan: if deleting the module would spread its complexity across its callers, it earns its place; if callers would barely change, fold it into them. One adapter is a hypothetical seam, two is a real one: add an interface only when a second implementation or caller exists.

   Map the source files and their tests to the owning module before the first move. Use the [language-specific directory layouts](../design-module-boundaries/SKILL.md#plan-the-directory-layout) to choose a cohesive subpackage or directory and mirror it in the tests. Land each slice in that layout as it moves. Use the line budget to check the refactor and let ownership determine where files belong. If a single root script grows into multiple source files, put the extracted code in its planned directory and keep the existing script as the entry point.
5. **Redirect one slice.** Use `work-within-a-module` and the matching skill from [implementation skills](../design-a-user-flow/references/implementation-skills.md). Keep the old entry point as a thin adapter where callers need compatibility. Move the rule and its authority together so two paths cannot write or enforce it independently. Migrate callers in an order that keeps each intermediate state usable. A removal names an owner who edits the callers, marks the old path with the language's deprecation attribute so every use warns, and includes a delete step.
6. **Prove behavior and structure.** Run the baseline and focused checks after each slice. Confirm callers use the agreed public contract and former writers cannot bypass it. Remove the superseded path once compatibility checks support removal.
7. **Check the finish criteria.** Stop when the agreed responsibility has one owner, its source and tests follow the planned layout, intended callers have moved, and the behavior and dependency checks pass. Record remaining coupling and temporary exceptions.
8. **Review scope before expanding.** If a slice needs work outside the agreed budget, update the plan and follow the project's approval process.

## Example: save an order from CLI and web

Characterize both adapters, including validation failure and a notification retry after the order is saved. Capture exit or HTTP status, response shape, order ID, stored rows, and notification attempts. Keep parsing and presentation in the adapters. Give the save operation ownership of order invariants, the ID and commit policy, and the boundary at which notification work begins. Keep the existing transaction and retry mechanism through the extraction. Reuse the same save operation from each caller, then check both public paths and confirm the old code can no longer create a second write path.

## Worked example for an installer with several backends

Suppose a change to marketplace registration prompts a proposal to extract all four branches of this plugin's installer. Start with the caller's contract. A contributor can invoke `install.sh` from outside the checkout, and a failed registration must stop the Codex branch before it attempts installation.

Characterize the existing script with recording stand-ins for the agent CLIs at the front of `PATH`. Have each stand-in record its arguments separately so paths containing spaces remain distinguishable. Run these cases from a different working directory.

| Input | Expected calls and exit |
| --- | --- |
| Unknown host or option | Usage on standard error, exit 2, no agent calls. |
| Codex, marketplace remove or add fails | Exit 1, and no plugin-add call. |
| Codex, marketplace root already matches | Plugin add with the marketplace-qualified name, and no marketplace add. |
| Claude, marketplace path already matches | Marketplace update, then plugin install or plugin update. |
| Grok | Uninstall each existing entry, then one plugin install with `--trust` on the staged plugin directory. |
| Antigravity | Strict validation of the staged plugin, then one plugin install of that directory. |

If only Codex registration changes, keep the public script and isolate that sequence first. A shared helper that also wraps the other hosts would add calls those hosts do not make. Run the same traces before and after the move. A second recorded call after the marketplace command fails exposes a behavior change even if every successful installation still follows the expected path.
