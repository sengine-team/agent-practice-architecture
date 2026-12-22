---
name: work-within-a-module
description: Use when implementing a bounded change in an existing module and nearby callers, shared contracts, or generated files could expand the patch. For deciding module ownership or dependency direction, use design-module-boundaries.
---
<!-- agent-practice-docs: ignore -->

# Work within a module

Tie each edit to an authorized outcome. Identify the module by who owns its behavior and public interfaces, even when its files span directories.

## Set the edit boundary

Before writing, read the repository guidance and record the starting revision, if any, and relevant pre-existing changes. Identify editable files or path patterns, inspect-only references, and protected paths. Explicit exclusions take precedence over broad patterns. List the required behavior and companion edits, with a check for each outcome. Preserve existing work and identify your own changes if you edit a file that already has changes.

If the touched module's `[[module]]` entry in `agent-practice-sprawl.toml` has a `parent` key, read the surface charter it names before editing, and the app charter named by that charter's `parent`, if any. Read nothing further up. Follow its rules and copy its `reference` example for new user-facing behavior; list the files in its `enforced_by` among your checks. Without a `parent` key or charter, continue with the steps here. Do not scan sibling modules for conventions the charter records.

When evidence reveals a necessary edit already within the user's authority, record the path and reason before editing it. Ask before expanding into another owner's scope, an explicit exclusion, or a new user-visible obligation. Continue independent work where possible. A failing check does not expand edit authority.

## Order contract and consumer changes

Name the authoritative definition, its owner, derived files, and affected consumers. Follow the repository's compatibility rules. Change the owning definition first, regenerate derived files, then update affected consumers and tests as appropriate. For components that land or release independently, specify which versions must coexist and the landing order that keeps each intermediate state usable. While both versions run, a v2 write, then a v1 edit of an unrelated field, then a v2 read must keep both the new field and the edit, unless old writers reject before writing. Read-modify-write preserves unknown fields. Add an unknown arm to a closed enum before writing a new variant. Include existing persisted data and clients in the compatibility checks.

Use `design-module-boundaries` when ownership or dependency direction needs a design decision. Use `design-programmatic-interfaces` when defining or changing the public operation. Use `design-data-evolution` when the stored shape changes. Use `design-test-boundaries` when the patch adds or changes tests. Verify affected callers through the supported entry point.

## Verify the patch and behavior

Include a final patch check in the implementation plan. Run `scripts/check_patch_boundary.py` to compare the finished diff against the recorded boundary deterministically. It accounts for task commits since `--base`, staged and unstaged changes, untracked files, deletions, and both paths of renames, and exits `1` on out-of-scope edits, excluded paths, unapproved shared-contract changes, or generated-file drift.

```sh
python3 scripts/check_patch_boundary.py \
  --base <start-rev> \
  --allow "<module-glob>" \
  --exclude "<protected-glob>" \
  --contract "<shared-contract-glob>" \
  --generated "<generated-glob>"
```

In a project using `agent-practice-sprawl.toml`, pass `--module <name>` (and `--include-tests` when module tests are in scope) to load `[[module]]` paths and `[growth] generated` directly. Pass `--allow-contract-change` and `--allow-generated-change` only when a contract update and its regenerated outputs are both authorized; when both `--contract` and `--generated` are set, changing only one side still fails with `generated-drift`. Add `--format json` for machine-readable output. Resolve uncertain attribution before claiming the patch is in scope.

Run repository-native behavior and architecture checks for the affected relationships, such as dependency direction, private API access, cycles, and generated-contract drift. A patch can stay within editable paths and still violate a structural rule. If a targeted check is unavailable, inspect the affected dependencies and report what remains unverified.

The final report has these parts, in order:

- **Boundary:** the starting revision, editable paths, inspect-only references, and protected paths.
- **Patch check:** each changed path from task commits, staged and unstaged changes, new files, deletions, and both paths of renames, each marked inside or outside the recorded boundary.
- **Scope changes:** the path and reason for each edit added after the boundary was set.
- **Outcomes:** each required outcome with its check result or evidence, and any relationship left unverified.

For example, in a layered drawing app identify the document owner, pen and camera adapters, and public consumer tests before editing. Check that old drawings still load and retain their content. If a new client must resume editing, exercise the supported interface with the saved document ID and revision. Check the affected stroke and camera inputs, stale revision handling, and the preview's source revision. When both entry points support undo, verify that they share the same history rules.

## Apply implementation guidance

Load the implementation skill for the language, package tooling, and tests from [implementation skills](../design-a-user-flow/references/implementation-skills.md). That list also covers isolated worktrees.
