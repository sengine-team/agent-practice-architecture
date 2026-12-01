set dotenv-filename := ".env.just"
set positional-arguments

# List available recipes.
default:
    @just --list

# Install this checkout for one agent (claude, codex, grok, or agy).
install agent:
    @sh ./install.sh "$1"

# Run the full gate: package, tests, docs and sprawl.
check: check-package test check-docs agent-practice-sprawl

# Run the full local and CI gate.
ci: check

# Check the indexed docs with Agent Practice Docs.
check-docs:
    @agent-practice-docs reindex --repo . >/dev/null
    @agent-practice-docs check --repo . --strict

# Compare growth with the Sprawl baseline. Pass options such as --format json.
agent-practice-sprawl *args:
    @agent-practice-sprawl check --no-update "$@"

# Check packaged files and links.
check-package:
    @scripts/with-build-scratch bash plugin/tests/run.bash

# Run pytest. Pass options or paths as needed.
# agent-practice-builds: pytest
test *args:
    @scripts/with-build-scratch uv run --no-project --with pytest --with pytest-timeout python -m pytest -q "$@"

# Remove this project's completed, marked scratch runs.
clean:
    @scripts/clean-build-scratch agent-practice-architecture
