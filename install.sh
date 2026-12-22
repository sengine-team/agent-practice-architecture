#!/bin/sh
# Register this checkout with Claude Code, Codex, Grok, and Antigravity.
# POSIX entry so `sh ./install.sh` re-execs the bash implementation.
set -eu

case $0 in
/*) script=$0 ;;
*) script=./$0 ;;
esac
root=$(CDPATH='' cd -P "$(dirname "$script")" && pwd) || exit 1
if ! command -v bash >/dev/null 2>&1; then
	printf '%s\n' "install.sh: bash 4.2 or newer is required" >&2
	exit 1
fi
# Refuse Bash 3.2, which macOS still ships, before the bash script runs.
if ! bash -c '[ "${BASH_VERSINFO[0]}" -gt 4 ] || { [ "${BASH_VERSINFO[0]}" -eq 4 ] && [ "${BASH_VERSINFO[1]}" -ge 2 ]; }'; then
	printf '%s\n' "install.sh: bash 4.2 or newer is required" >&2
	exit 1
fi
exec bash "$root/scripts/install-main.bash" "$@"
