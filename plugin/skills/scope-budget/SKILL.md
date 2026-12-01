---
name: scope-budget
description: Use when a proposed plan adds modules, services, protocols, wrappers, or a substantial amount of code.
---

# Budget the scope of a change

Write a short scope budget in the active plan before it is approved. If there is no plan yet, carry the budget forward with the design. List the new responsibilities, interfaces, dependencies, and approximate code size. Tie each addition to a requested outcome and name its first caller. Account for removals and identify temporary adapters with their removal condition.

Use limits the project already declares. Where it has none, propose a budget. Discuss increases before implementing work outside the agreed scope. Record substantive rejected options with the decision.

Check existing project code and established libraries before implementing parsing, IPC, authentication, retries, filesystem watching, or time handling. Record the viable choices and why the proposed one fits.

If the project uses Agent Practice Sprawl, use `agent-practice-sprawl:agent-practice-sprawl` for its configured limits, module charters, and library search rules. Put its `Complexity budget` and `Library search` sections in the active plan. Run `agent-practice-sprawl plan-lint` for plans covered by the project's configured globs, and return findings to the planner. If the tool is unavailable, record the pending check and use the project's declared limits.

Review the budget again when the plan changes. A refactor should show which existing responsibilities move and which genuinely new responsibilities it adds.

## Worked budget for optional build scratch space

Two check recipes need private temporary directories on machines with a configured scratch disk. A contributor may reclaim finished runs while another checkout is testing. List the callers and the evidence each one needs before estimating the work.

| Caller | Responsibility to budget | Observable result |
| --- | --- | --- |
| Package and test recipes | Share one command wrapper. With a configured root it creates and locks a directory for the child process. | Two invocations receive different temporary directories. With the setting absent, a child inherits the usual environment. |
| Cleanup recipe | Reclaim this project's marked, idle directories under the configured root. | Cleanup during a run leaves its directory in place. A second cleanup after exit removes it. An unmarked sibling survives both calls. |

In the architecture checkout, the budget is two shell scripts, one optional setting (`BUILD_SCRATCH_ROOT`), and no background process. To estimate size from this implementation, run `wc -l scripts/{with-build-scratch,clean-build-scratch}` in Bash and count the recipe changes separately. The wrapper and cleaner share a marker and a directory lock, so changes to either convention affect both scripts.

Deleting each directory as the child exits would avoid a separate cleanup command, but an interrupted wrapper could leave files behind. Explicit cleanup can reclaim those later and costs a separate invocation. A periodic service would add scheduling and installation responsibilities. Reopen that choice if someone needs unattended reclamation.
