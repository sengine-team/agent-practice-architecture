---
name: verify-app
description: Verify the local architecture skill bundle, request an import design and collect runtime evidence in a consuming project.
---

# Verify the architecture plugin

## Launch

From the repository root, run the following in one shell. Choose a writable scratch volume through TMPDIR if needed. Use the native Codex CLI, or a launcher that honors HOME, XDG_DATA_HOME and CODEX_HOME.

```sh
set -eu
run=$(mktemp -d "${TMPDIR:-/tmp}/architecture-verify.XXXXXXXX")
mkdir -p "$run/profile/installer" "$run/evidence"
printf 'Evidence directory: %s\n' "$run/evidence"
HOME="$run/profile" XDG_DATA_HOME="$run/profile/data" CODEX_HOME="$run/profile" ./install.sh --host codex >"$run/evidence/install.log" 2>&1
```

## Doctor

Before launch, check `command -v codex`, `command -v agent-practice-docs` and `test -r ./install.sh`.

Run `agent-practice-docs new feature doctor-probe --status draft --dry-run` to confirm the Docs CLI supports feature pages. If the probe rejects the feature kind, select a feature-capable Docs CLI on PATH and repeat the probe. If none is available, record the feature-map check as Unrun with the CLI error.

For runtime replay, locate the target build, its normal entry point and its fixture reset procedure.

## Drive

1. For `feat.install-bundle` and `feat.confirm-bundle`, follow [installation](../../../docs/features/install-skills.md). Run the list command with `CODEX_HOME="$run/profile"` and save its output to `$run/evidence/list.log`. Inspect the `Installed plugin root:` directory in `install.log` and save the eleven installed skill names in `skills.log` beside it.
2. For `feat.install-help`, `feat.install-dry-run`, and `feat.install-stage-only`, follow [the unified installer](../../../docs/features/install-contract.md) with `HOME="$run/profile/installer"` and `XDG_DATA_HOME="$run/profile/installer/data"` for each command. This starts the dry-run check with an empty home. When `claude` is on `PATH`, also run the positional dry-run for `feat.install-positional`. Otherwise record it as Unrun. Save stdout, stderr, exit status and the filesystem checks under `$run/evidence/`.
3. For `feat.contract-race`, `feat.contract-compatibility`, `feat.contract-removal`, and `feat.contract-coexistence`, open the skill named on [the contract page](../../../docs/features/cross-language-contracts.md). Save the matching sentences in `$run/evidence/contracts.md`.
4. For `feat.design-resume`, give the [design request](../../../docs/features/design-import.md) to a session with the skill loaded. To start a fresh session against this install, run `CODEX_HOME="$run/profile" codex --no-daemon`. Save the response in `$run/evidence/design.md` and compare its actions and acceptance cases with the feature page.
5. For `feat.replay-import` and `feat.record-outcomes`, follow the [verification request](../../../docs/features/verify-import.md) in the consuming project. Run its documented build against disposable data. Save the replay transcript and observed IDs under `$run/evidence/`. Record missing prerequisites before attempting the replay.

## Evidence

Write one row per ID to `$run/evidence/results.md`. Include the build, command or prompt, expected and observed outcomes, evidence file and verdict. Use Pass for an observed match, Fail for a mismatch and Unrun with the reason when the action could not run. Keep failed attempts with later retries.

## Cleanup

Stop the target build with its documented shutdown command. Remove only the disposable profile, then confirm the summary survives.

```sh
rm -rf "${run:?}/profile"
test -s "$run/evidence/results.md"
```

## Helpers

Install checks use the native host CLIs. Runtime replay uses the consuming project's normal runner and fixture. The repository gate needs `just` and the [contributor toolchain](../../../docs/manual.md#contribute-to-this-repository).

After editing the feature map, run `agent-practice-docs reindex && agent-practice-docs check --strict && just check` from the checkout.

The CI entry point is `just ci`.

## Feature-to-Source Map

| Feature page | Source paths relative to the repository root |
| --- | --- |
| [install-skills.md](../../../docs/features/install-skills.md) | `install.sh`, `scripts/install-main.bash`, `scripts/install_stage.py`, `scripts/install_query.py`, `.agents/plugins/marketplace.json`, `plugin/.codex-plugin/plugin.json`, `plugin/skills/*/SKILL.md` |
| [install-contract.md](../../../docs/features/install-contract.md) | `install.sh`, `scripts/install-main.bash`, `scripts/install_stage.py`, `scripts/install_query.py`, `docs/manual.md` |
| [cross-language-contracts.md](../../../docs/features/cross-language-contracts.md) | `plugin/skills/design-module-boundaries/SKILL.md`, `plugin/skills/design-programmatic-interfaces/SKILL.md`, `plugin/skills/refactor-into-modules/SKILL.md`, `plugin/skills/work-within-a-module/SKILL.md` |
| [design-import.md](../../../docs/features/design-import.md) | `plugin/skills/design-a-user-flow/SKILL.md`, `plugin/skills/design-a-user-flow/references/*.md` |
| [verify-import.md](../../../docs/features/verify-import.md) | `plugin/skills/verify-user-flow/SKILL.md`, `plugin/skills/design-a-user-flow/references/*.md` |
