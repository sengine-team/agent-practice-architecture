set dotenv-filename := ".env.just"
set positional-arguments

# List available recipes.
default:
    @just --list

# Install this checkout for one agent (claude, codex, grok, or agy).
install agent:
    @sh ./install.sh "$1"

# Run the full gate: shell lint, package, tests, docs and sprawl.
check: lint check-package test check-docs agent-practice-sprawl

# Run the full local and CI gate.
ci: check

# Check the indexed docs with Agent Practice Docs.
check-docs:
    @agent-practice-docs reindex --repo . >/dev/null
    @agent-practice-docs check --repo . --strict

# Compare growth with the Sprawl baseline. Pass options such as --format json.
agent-practice-sprawl *args:
    @agent-practice-sprawl check --no-update "$@"

# Check shell formatting and static diagnostics.
lint:
    shfmt -ln posix -d install.sh scripts/clean-build-scratch scripts/copy-build-scratch-env scripts/with-build-scratch
    shellcheck -s sh install.sh scripts/clean-build-scratch scripts/copy-build-scratch-env scripts/with-build-scratch
    shfmt -ln bash -d plugin/tests/run.bash
    shellcheck -s bash plugin/tests/run.bash

# Check packaged files and links.
check-package:
    @scripts/with-build-scratch bash plugin/tests/run.bash

# agent-practice-builds: pytest
[doc("Run pytest. Pass options or paths as needed.")]
test *args:
    @scripts/with-build-scratch uv run --no-project --with pytest --with pytest-timeout python -m pytest -q "$@"

# Remove this project's completed, marked scratch runs.
clean:
    @scripts/clean-build-scratch agent-practice-architecture

# Copy .env.just into each new git worktree of this checkout (idempotent).
install-worktree-hook:
    #!/bin/sh
    set -eu
    cmd='m=$(git worktree list --porcelain | sed -n "1s/^worktree //p"); f="$m/scripts/copy-build-scratch-env"; test ! -f "$f" || sh "$f"'
    git config --local hook.build-scratch-env.command "$cmd"
    git config --local --replace-all hook.build-scratch-env.event post-checkout
