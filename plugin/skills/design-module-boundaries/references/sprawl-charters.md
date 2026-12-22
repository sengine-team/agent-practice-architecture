# Agent Practice Sprawl charters and migrations

Use this reference when the project has adopted Agent Practice Sprawl charters.

## Charter and contract example

An invoicing app adds `billing`, `ledger` and `notify` beside `api`. Each gets a `[[module]]` charter with `name`, `paths`, `budget_lines` and `reason` as the `agent-practice-sprawl` skill shows, plus these keys for `notify`:

```toml
owns = "Sending invoice emails with bounded retry"
capabilities = ["network"]
consumers = ["billing"]
may_import = []
public = ["src/invoicing/notify/__init__.py"]
external = []                     # smtplib is standard library
exceptions = [
  { import = "invoicing.ledger.accounts", reason = "address lookup moves to billing in step 3", expires = "2027-01-15" },
]
```

Only `api` and `billing` combine the lower modules: `billing` sets `may_import = ["ledger", "notify"]`, and `ledger` and `notify` each list `billing` in `consumers`. `agent-practice-sprawl rules generate` then writes the import-linter contracts. Import target: `notify -> ledger`, 1 today, 0 after step 3.

## Import rules in the charter

Every proposed charter fills `may_import`, `public`, `external` and `exceptions`. Leave none out. An empty value is a decision, and leaving a key out is a different decision. `capabilities` uses only the names the agent-practice-sprawl skill lists. A Functional Core that performs no I/O uses `capabilities=[]`.

The agent-practice-sprawl skill owns what each key means, which findings it produces, and which commands write the rule files. Read the [Agent Practice Sprawl skill](https://github.com/sengine-team/agent-practice-sprawl/blob/master/skills/agent-practice-sprawl/SKILL.md) for the current charter fields and rule-generation command. Do not write a `[[boundary]]` command or a file under `.agent-practice-sprawl/rules/` by hand.

For each import the design removes, put a numeric target in the plan: the count today, the count after each step, and the step that reaches zero, such as `billing->notify: 3 today, 1 after step 2, 0 after step 4`. Use agent-practice-sprawl's `boundary-edges` count, keyed `a->b`.

When a split moves code that imports other modules, edit each imported module's `consumers` in the same change: add the new module, and drop the old one when none of its remaining code imports that module. An importer the charter does not list can raise `refactor-due` on the imported module.

## Redesign an existing module

Redesign a module when its scope has grown or shrunk past its charter. Start one when any of these holds:

- `agent-practice-sprawl check --full --no-update` reports `refactor-due` for it.
- Its `owns` sentence no longer describes its code.
- A `module-capability` or `module-consumer` finding shows a capability or a consumer its charter does not list.
- Its `budget_lines` has been raised more than once. Inspect the project’s config history with `git log --follow -p -- <config-file>`, including raises under an earlier module name.
- A project architecture review recommends `split`, `merge` or `promote`.
- It has almost no code or consumers left.

Pick one operation for the module:

| Operation | Use it when |
| --- | --- |
| Split | It holds groups that change for different reasons. It becomes two or more modules. |
| Merge or inline | It and a neighbour change together, or it is too small to earn a boundary. It joins the neighbour. |
| Extract | Several modules use it. It becomes a shared package or library with its own charter. |
| Re-charter | Only the `owns` sentence is stale. The paths stay; the charter is rewritten in place. |
| Retire | Nothing it owns is still needed. Record the retirement with `decision-records`, and guard any deleted code with a `[[rejected]]` entry. |

**The output is a charter change proposal for the owner.** Charter changes are the owner's decision. Until the owner approves, do not edit any `[[module]]` entry, `budget_lines` or the import rules. The proposal is a `status: proposed` decision record plus its plan, as `decision-records` describes. The plan holds:

- each affected charter before and after, as `[[module]]` entries;
- a table of which file goes to which module;
- the allowed import edges before and after, as each charter's `may_import`, `public`, `external` and `exceptions`;
- each existing import that will cross a new line, as a charter exception, with the plan step that removes it and a numeric target for its count;
- each new module's `budget_lines`, set as `scope-budget` says for a split module.

**Once approved, the proposal is the goal for `refactor-into-modules`.** Two rules hold until it is finished:

- **The old module may only shrink.** Add no file or responsibility to it, and never raise its `budget_lines`. Lower its limit as code leaves.
- **Every import that crosses a new line becomes a dated exception.** Put it in the importing module's charter `exceptions`, with an `expires` date and a reason naming the plan step that removes it. List the same imports in the plan. Add no exception after the new charters land, so the count can only fall.

**The split is finished when all of these hold:**

- The old module's charter is gone, or re-chartered with an `owns` sentence that describes what is left.
- No file is in two modules: no source file from `git ls-files` matches the `paths` of more than one module.
- Each dated exception is removed, or a later plan holds the step that removes it.
- `agent-practice-sprawl check --full --no-update` reports no new finding for the new modules, `refactor-due` included.
