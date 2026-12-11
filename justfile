set dotenv-filename := ".env.just"
set positional-arguments

# List available recipes.
default:
    @just --list

# Install this checkout. Arguments go to ./install.sh.
install *args:
    @sh ./install.sh "$@"

# Exercise all four native host CLIs in a private HOME. Set NATIVE_HOST_PATH first.
test-native-install:
    @bash tests/native-install.bash

# Run the full gate: config, shell lint, package, tests, docs and sprawl.
check: format-check-config lint lint-config check-package test check-docs agent-practice-sprawl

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
    shfmt -ln bash -d plugin/tests/run.bash scripts/install-main.bash tests/test_install.bash tests/install/harness.bash tests/install/selection.bash tests/install/registration.bash tests/install/staging.bash tests/native-install.bash
    shellcheck -s bash -x plugin/tests/run.bash scripts/install-main.bash tests/test_install.bash tests/install/harness.bash tests/install/selection.bash tests/install/registration.bash tests/install/staging.bash tests/native-install.bash

# Check justfile and TOML formatting.
format-check-config: format-check-just-config format-check-toml-config

# Lint Markdown, TOML and YAML.
lint-config: lint-md-config lint-toml-config lint-yaml-config

format-check-just-config:
    #!/bin/sh
    set -euf
    IFS='
    '
    set -- $(git -c core.quotepath=off ls-files -- '*justfile' '*Justfile' '*.just')
    [ "$#" -gt 0 ] || { echo "no justfiles; skipping"; exit 0; }
    for f in "$@"; do just --unstable --fmt --check --justfile "$f"; done

format-check-toml-config:
    #!/bin/sh
    set -euf
    IFS='
    '
    set -- $(git -c core.quotepath=off ls-files -- '*.toml')
    [ "$#" -gt 0 ] || { echo "no TOML files; skipping"; exit 0; }
    command -v taplo >/dev/null || { echo "install taplo" >&2; exit 1; }
    taplo fmt --check "$@"

lint-toml-config:
    #!/bin/sh
    set -euf
    IFS='
    '
    set -- $(git -c core.quotepath=off ls-files -- '*.toml')
    [ "$#" -gt 0 ] || { echo "no TOML files; skipping"; exit 0; }
    command -v taplo >/dev/null || { echo "install taplo" >&2; exit 1; }
    taplo lint "$@"

lint-md-config:
    #!/bin/sh
    set -euf
    IFS='
    '
    set -- $(git -c core.quotepath=off ls-files -- '*.md')
    [ "$#" -gt 0 ] || { echo "no Markdown files; skipping"; exit 0; }
    command -v markdownlint-cli2 >/dev/null || { echo "install markdownlint-cli2" >&2; exit 1; }
    markdownlint-cli2 "$@"

lint-yaml-config:
    #!/bin/sh
    set -euf
    IFS='
    '
    set -- $(git -c core.quotepath=off ls-files -- '*.yml' '*.yaml')
    [ "$#" -gt 0 ] || { echo "no YAML files; skipping"; exit 0; }
    command -v yamllint >/dev/null || { echo "install yamllint" >&2; exit 1; }
    yamllint --strict "$@"

# Check packaged files and links.
check-package:
    @scripts/with-build-scratch bash plugin/tests/run.bash

# agent-practice-builds: pytest
[doc("Run pytest. Pass options or paths as needed.")]
test *args:
    @scripts/with-build-scratch bash tests/test_install.bash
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
