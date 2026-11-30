#!/bin/sh
set -eu

usage() {
	echo 'Usage: sh install.sh {claude|codex|grok|agy}'
}

if [ "$#" -ne 1 ]; then
	usage >&2
	exit 2
fi
case $1 in
-h | --help)
	usage
	exit 0
	;;
claude | codex | grok | agy) ;;
*)
	usage >&2
	exit 2
	;;
esac

if ! command -v "$1" >/dev/null 2>&1; then
	echo "Install the $1 CLI and make it available on PATH first." >&2
	exit 1
fi

# Resolve the checkout even when launched from another working directory.
case $0 in
/*) script=$0 ;;
*) script=./$0 ;;
esac
CDPATH='' cd -P "$(dirname "$script")"
case $1 in
claude) exec claude plugin install agent-practice-architecture --marketplace "$PWD" ;;
codex)
	codex plugin marketplace add "$PWD" || exit "$?"
	exec codex plugin add agent-practice-architecture@agent-practice-architecture-local
	;;
grok | agy) exec "$1" plugin install "$PWD/plugin" ;;
esac
