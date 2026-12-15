---
name: design-module-boundaries
description: Use when a plan introduces or moves responsibility for behavior, authoritative state, or a public contract, including duplicated rules, hidden writes, new consumers, or dependency cycles, or when an existing module has outgrown or outlived its charter and needs a split, merge, extract, re-charter or retirement.
---

<!-- agent-practice-docs: ignore -->

# Design module boundaries

Give each rule and piece of authoritative state one owner. Plan the source and test directories for each new or changed boundary. Record the decisions below in the current design or in the existing plan's file structure section before mapping files and tasks. A change within an established boundary follows the normal planning path.

Keep domain rules in a Functional Core with no I/O. The Imperative Shell owns files, network, clocks, and UI. Wire adapters in one composition root. Hide secrets that are likely to change, such as a storage format or a vendor API (Parnas). Apply the Ousterhout deletion test to each new module: if deleting it would spread its complexity across callers, it earns its place; if callers would barely change, fold it into them. A Functional Core charter uses `capabilities=[]`.

Before changing an established boundary, use [decision records](../decision-records/SKILL.md#check-prior-decisions) to recover its rationale. Use [scope-budget](../scope-budget/SKILL.md) when the change adds modules or other scope. Use `design-domain-states-and-boundaries` when the plan names states, trust-boundary parsing, multi-step partial failure, or asynchronous handoffs across timers, queues, files, shared stores, or actors. Use `design-data-evolution` when persisted schema or stored bytes change. Use `design-test-boundaries` when deciding what tests may fake and which contracts they share.

If the project uses Agent Practice Sprawl, use `agent-practice-sprawl:agent-practice-sprawl` to check the affected charters and line budgets. Return the proposed charter changes and before-and-after `budget_lines` to the active design or plan for review. Include the test lines Agent Practice Sprawl counts against each module.

When an existing working prototype needs these boundaries introduced incrementally, use `refactor-into-modules` to capture behavior and migrate callers.

| Decision | What to record |
| --- | --- |
| Ownership | Name the owner of each affected rule and invariant, who can invalidate it, and where the write decides. A check followed by a separate write is a race: enforce the invariant with an atomic update, compare-and-set on the revision, a unique constraint, or a single writer. A derived cache, index, or view is never an input to a write. Name who can write the authoritative state and how other modules read it. Put rules in the Functional Core. Keep I/O in the Imperative Shell. |
| Secrets and depth | Name the design decisions the module hides (Parnas): storage format, vendor protocol, clock, or identifier scheme. Apply the deletion test (Ousterhout): keep the module only when removing it would spread complexity. A shallow wrapper that only forwards calls does not earn a boundary. |
| Composition root | Name the one place that constructs adapters and injects them. The Functional Core never constructs infrastructure. Tests supply fakes at that same root. |
| Dependencies | Write each changed edge as `consumer → contract it calls`. Trace real callers. Check for cycles, writes that bypass the owner, and rules duplicated across callers. For decoupled handoffs across timers, queues, files, or shared stores, map every `producer → state handoff → wake-up → consumer` boundary and confirm one authoritative writer per lifecycle transition (no silent dead-ends or competing channels) with `design-domain-states-and-boundaries`. If infrastructure varies, have the owner define the operations it needs and let application wiring supply the implementation. |
| Consumer compatibility | List existing entry points and the inputs, outcomes, errors, and ordering or retry guarantees callers rely on. Include older persisted data where supported. For an intentional change, identify affected consumers and order the migration so each step keeps its callers working. Use `design-programmatic-interfaces` when an operation gains or changes a programmatic caller. |
| Ownership and import rules | Record each module’s scope, public entry points, callers, permitted imports, and migration exceptions. Use the project’s existing format. A project using Agent Practice Sprawl can follow [Agent Practice Sprawl charters and migrations](references/sprawl-charters.md). |
| Directory layout | Map each affected responsibility to its source directory and corresponding test module. Show the public entry point and which files stay private to the module. |
| Test evidence | Name a repo-native test and its expected outcomes. Exercise the owner through a public operation with controlled dependencies so the test runs independently of unrelated application components. Add a focused integration check where wiring or real storage matters. When writers can compete, run them on the real store and assert exactly one update lands. Replay a redelivery after commit and before acknowledgement and count one effect. Check each affected entry point for compatibility or its intended change. |

## Plan the directory layout

Group files that implement one feature or domain responsibility in a language-idiomatic subpackage or directory from the first multi-file slice. Reuse the owning directory when the boundary already exists. Plan new directories around cohesive responsibilities before files accumulate as siblings in a shared source directory. Use line budgets to check the proposed design and let ownership determine when to split.

Mirror each source module in the tests so its contract checks are easy to find. Use the project's test conventions, whether tests live in a parallel tree or alongside the source.

| Language | Example layout for an orders feature |
| --- | --- |
| Python | An `orders/` subpackage inside the application package, with `tests/orders/` for its contract checks. |
| Rust | A module entry in `orders.rs` with child modules in `orders/`, and module-local unit tests or a matching `tests/orders.rs` integration test. Use a workspace crate when the boundary needs its own dependency or build unit. |
| TypeScript or JavaScript | An `orders/` feature folder with a public entry point and colocated tests or a matching `tests/orders/` folder. |
| C++ | An `orders/` CMake subdirectory with a target for the module and a matching `tests/orders/` test target. |
| QML | An `Orders/` QML module with its URI and registration, and matching QML tests such as `tests/Orders/tst_Orders.qml`. |
| Shell | An `orders` library under `lib/orders/` and corresponding tests under `tests/orders/`. |

In a multi-file project, keep source and test modules under directories such as `src/`, `scripts/`, and `tests/`. Reserve the repository root for README, LICENSE or notices, build tooling, manifests, config, and at most one conventional entry script.

## Layered drawing example

The document module owns contents, revisions, edit rules, and undo history, and both UI gesture handling and API handlers call its edit contract. Its focused test applies a transform through that contract with a controlled store, then submits an edit against the old revision and asserts a conflict with no state change. The [worked example](../design-a-user-flow/references/worked-example-drawing.md#module-boundaries) adds the preview service, shared undo, and older-drawing checks.

## When two repositories use the same recipe name

Should a shared build hook suggest `just test` whenever it sees `pytest`? Agent Practice Architecture and Agent Practice Diagramming both have a recipe named `test`. Architecture forwards arguments to pytest. Diagramming forwards them to ShellSpec and supports a different filter syntax. Inspect both callers before treating the shared name as a contract.

Give the consuming project ownership of the mapping. Architecture declares `# agent-practice-builds: pytest` directly above its variadic test recipe. The Builds hook reads that declaration and suggests a command. The recipe owns argument forwarding and execution. This costs adopters one annotation. Inferring the mapping from the recipe name would send pytest arguments to ShellSpec in Diagramming.

To reproduce the case, start in the Architecture checkout root with the Builds and Diagramming checkouts beside it under their repository names. Use a POSIX shell and Python 3.10 or newer for the hook. Running the suggested test also requires Bash, just, and uv with access to pytest. If the checkout configures `BUILD_SCRATCH_ROOT`, it needs a writable scratch directory and `flock`.

Send the same command as a tool event from each directory. The hook reads one JSON event on standard input. This runs the hook directly without installing a plugin or starting an agent.

```sh
hook="$PWD/../agent-practice-builds/plugin/hooks/remind.py"
for dir in . plugin/tests ../agent-practice-diagramming
do
    printf '%s\n' "$dir"
    (cd "$dir" && python3 "$hook" <<'EVENT'
{"tool_input":{"cmd":"pytest -k 'diagram_handoff or eleven_skills'"}}
EVENT
    ) || exit 1
done
```

Compare the hook output below each directory label with the table. Run the suggested command separately from the Architecture root.

| Working directory | Input | Expected observation |
| --- | --- | --- |
| Architecture checkout root | `pytest -k 'diagram_handoff or eleven_skills'` | The hook suggests `just test -k 'diagram_handoff or eleven_skills'`. Run it separately and the selected tests pass. |
| Architecture's `plugin/tests` | Same input | No suggestion. Looking up a parent recipe could change the meaning of relative test paths. |
| Diagramming checkout root | Same input | No suggestion. The unannotated ShellSpec recipe remains available to its own callers. |

For an optional integration, include a real project that declines it and name the expected behavior there. A passing opted-in case alone would also pass if the hook guessed from the recipe name.

## Redesign an existing module

Revisit the boundary when responsibility shifts, callers bypass it, or a change routinely crosses several modules. Run `scripts/rank_hotspots.py` to rank high-churn, high-complexity files before deciding whether to split, merge, extract, redefine, or retire the boundary. Record the before and after ownership, source and test directory moves, permitted dependencies, and the sequence for removing temporary exceptions.

```sh
python3 scripts/rank_hotspots.py --since 6.months --top 20
python3 scripts/rank_hotspots.py --overlaps-only
```

A split is ready when each moved responsibility has one owner, affected callers use its public contract, tests exercise both behavior and the changed dependencies, and `scripts/rank_hotspots.py --overlaps-only` exits `0` with no overlapping module globs in `agent-practice-sprawl.toml`. Name the scope and deadline for every remaining exception.

## Hand off the design

When a picture clarifies ownership, cross-module exchanges, or interaction points across shared stores and timers, use the [drawing reference](../design-a-user-flow/references/drawing-designs.md). If Agent Practice Diagramming drew it, include the reviewed diagram in the handoff. Otherwise list what the picture must show and mark the drawing open.

Leave the implementer the owners, module responsibilities, source and test layout, permitted dependency edges, migration targets, affected callers, migration order, and expected test outcomes. Use `work-within-a-module` to apply the boundaries during implementation.

Return the boundary and compatibility checks through the [active planner handoff](../design-a-user-flow/SKILL.md#hand-off-the-design).

Load the implementation and test skills for the target from [implementation skills](../design-a-user-flow/references/implementation-skills.md).
