---
kind: architecture
status: active
last_verified: 2026-12-20
---

# Surface charter format

A surface charter is a short Markdown file that records the conventions for one user-facing surface—a CLI, a web UI, an API, or an MCP server—so an agent does not have to read unrelated code to learn them. Each surface charter lives at `docs/charters/<surface>.md` in the repository that owns the surface.

## Agent Index

- **Kind:** architecture
- **Status:** active
- **Read when:** writing a surface charter (`docs/charters/<surface>.md`), wiring `parent` and `[layers]` in `agent-practice-sprawl.toml`, or implementing a charter reader or skill lookup.
- **Search terms:** surface charter, docs/charters, parent, layers, applies_to, enforced_by, reader contract, CLI charter, web UI charter.

## Front matter

Every surface charter starts with YAML front matter using five fixed keys:

| Key | Meaning |
| --- | --- |
| `surface` | Surface kind (`cli`, `web`, `api`, or `mcp`) and name |
| `parent` | Path or name of the app charter, if the repo has one; otherwise `""` |
| `applies_to` | List of Sprawl module names that implement the surface |
| `reference` | One canonical command, screen, endpoint, or tool to copy |
| `enforced_by` | Tests or lint rules that check the rules, or `review` |

Do not add extra manifest fields beyond `parent` in `agent-practice-sprawl.toml` until the pilot shows they are needed.

## Body sections

The body states the concrete rules for the surface in short, scannable sections:

- **CLI:** verbs, flag style, human output and `--json` shape, exit codes, and error wording.
- **Web UI:** layout, navigation, components, design tokens, empty/loading/error states, and the accessibility floor.
- **API or MCP:** endpoints or tool names, request/response envelopes, error codes, and auth or idempotency rules.

## Markdown example

```markdown
---
surface: "cli: example-tool"
parent: ""
applies_to:
  - cli
  - output
reference: "example-tool check --json"
enforced_by:
  - tests/test_cli_contract.py
---

# CLI surface charter

## Verbs and flags

- Subcommands use lowercase verbs (`check`, `measure`, `status`).
- Machine-readable output uses `--json`; flags use `--kebab-case`.

## Output and errors

- Human output goes to stdout; diagnostics and errors go to stderr.
- `--json` emits one JSON object with `status` and `items` keys.
- Exit `0` on success, `1` on check failure, `2` on usage error.
```

## Parent links and `[layers]` in `agent-practice-sprawl.toml`

Each module charter in `agent-practice-sprawl.toml` gains a `parent` key naming its layer or surface charter. The repository also sets the ordered `[layers]` table and a `layer` key per module. Sprawl already checks layers and allows imports only within a layer or downward.

```toml
[layers]
order = ["surface", "domain", "infra"]

[[module]]
name = "cli"
layer = "surface"
parent = "docs/charters/cli.md"
paths = ["src/cli/**"]
owns = "CLI argument parsing, output formatting, and exit codes."
```

## Ownership

- **Surface repo:** owns `docs/charters/<surface>.md` and the `parent`, `[layers]`, and `layer` declarations in its `agent-practice-sprawl.toml`.
- **Agent Practice Architecture:** owns this format reference and the skill lookup rules (`design-a-user-flow` and `work-within-a-module`). Skills read surface charters as documentation.
- **Agent Practice Sprawl:** owns parsing `parent` and reading surface-charter front matter; no other tool parses the front matter as a wire format.

## Reader contract

An agent working on a surface follows a fixed, bounded reading order and stops once it has the conventions for the change:

1. **Module:** the touched `[[module]]` charter in `agent-practice-sprawl.toml`.
2. **Layer:** the module's `layer` in `[layers]` (direction of allowed imports).
3. **Surface:** the `docs/charters/<surface>.md` file named by the module's `parent` key.
4. **App:** the app charter named by the surface charter's `parent` key, if non-empty.

Skills (`design-a-user-flow` and `work-within-a-module`) resolve the surface charter through the touched module's `parent` key and fall back to their generic guidance when no charter exists. Do not scan unrelated modules to infer conventions already recorded in the surface charter.
