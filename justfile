set dotenv-filename := ".env.just"
set positional-arguments

# List available recipes.
default:
    @just --list

# Install this checkout for one agent (claude, codex, grok, or agy).
install agent:
    #!/bin/sh
    set -eu
    case "$1" in
        claude) claude plugin install agentic-architecture --marketplace "$PWD" ;;
        codex)
            codex plugin marketplace add "$PWD"
            codex plugin add agentic-architecture@agentic-architecture-local
            ;;
        agy) agy plugin install "$PWD/plugin" ;;
        grok) grok plugin install "$PWD/plugin" ;;
        *) echo 'Usage: just install {claude|codex|grok|agy}' >&2; exit 2 ;;
    esac

# Run both package checks.
check: check-package test

# Run the full local and CI gate.
ci: check

# Check packaged files and links.
check-package:
    @scripts/with-build-scratch bash plugin/tests/run.bash

# Run pytest. Pass options or paths as needed.
# agentic-builds: pytest
test *args:
    @scripts/with-build-scratch uv run --no-project --with pytest python -m pytest -q "$@"

# Remove this project's completed, marked scratch runs.
clean:
    @scripts/clean-build-scratch agentic-architecture
