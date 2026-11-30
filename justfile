set dotenv-filename := ".env.just"
set positional-arguments

# List available recipes.
default:
    @just --list

# Install this checkout for one agent (claude, codex, grok, or agy).
install agent:
    @sh ./install.sh "$1"

# Run both package checks.
check: check-package test

# Run the full local and CI gate.
ci: check

# Check packaged files and links.
check-package:
    @scripts/with-build-scratch bash plugin/tests/run.bash

# Run pytest. Pass options or paths as needed.
# agent-practice-builds: pytest
test *args:
    @scripts/with-build-scratch uv run --no-project --with pytest python -m pytest -q "$@"

# Remove this project's completed, marked scratch runs.
clean:
    @scripts/clean-build-scratch agent-practice-architecture
