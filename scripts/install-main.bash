#!/usr/bin/env bash
# Stage this checkout and register it with the selected agent CLIs.
# Exit 0 on success, 1 on a runtime or prerequisite failure, 2 on bad usage.
set -euo pipefail

script_dir=$(CDPATH='' cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
root=$(CDPATH='' cd -P -- "$script_dir/.." && pwd)
query_py=$root/scripts/install_query.py

plugin_name=agent-practice-architecture
marketplace=agent-practice-architecture-local
plugin_id=$plugin_name@$marketplace

dry_run=0
uninstall=0
positional=
mode=auto
host_tokens=()
selected=()

usage() {
	cat <<'EOF'
Usage: ./install.sh [--host auto|all|claude|codex|grok|agy|none|<csv>] [--dry-run] [--uninstall] [-h|--help]
       ./install.sh [claude|codex|grok|agy]
EOF
}

die() {
	printf 'install.sh: %s\n' "$*" >&2
	exit 1
}

usage_error() {
	printf 'install.sh: %s\n' "$*" >&2
	usage >&2
	exit 2
}

host_label() {
	case $1 in
	claude) printf '%s\n' "Claude Code" ;;
	codex) printf '%s\n' "Codex" ;;
	grok) printf '%s\n' "Grok" ;;
	agy) printf '%s\n' "Antigravity (agy)" ;;
	*) die "unknown host: $1" ;;
	esac
}

trim() {
	local value=$1
	value=${value#"${value%%[![:space:]]*}"}
	value=${value%"${value##*[![:space:]]}"}
	printf '%s\n' "$value"
}

add_selected() {
	local have
	for have in "${selected[@]+"${selected[@]}"}"; do
		[[ $have == "$1" ]] && return 0
	done
	selected+=("$1")
}

take_positional() {
	[[ -n $1 && -z $positional ]] || usage_error "unexpected argument: $1"
	case $1 in claude | codex | grok | agy) positional=$1 ;; *) usage_error "unknown positional host: $1" ;; esac
}

parse_args() {
	while [[ $# -gt 0 ]]; do
		case $1 in
		-h | --help)
			usage
			exit 0
			;;
		--dry-run)
			dry_run=1
			shift
			;;
		--uninstall)
			uninstall=1
			shift
			;;
		--host=*)
			host_tokens+=("${1#*=}")
			shift
			;;
		--host)
			[[ $# -ge 2 ]] || usage_error "--host needs a value"
			host_tokens+=("$2")
			shift 2
			;;
		--)
			shift
			break
			;;
		-*)
			usage_error "unknown option: $1"
			;;
		*)
			take_positional "$1"
			shift
			;;
		esac
	done
	if [[ $# -gt 0 ]]; then
		usage_error "unexpected argument: $1"
	fi
	if [[ -n $positional && ${#host_tokens[@]} -gt 0 ]]; then
		usage_error "use either --host or a positional host, not both"
	fi
	if [[ -n $positional ]]; then
		printf 'install.sh: positional host is deprecated; use --host %s\n' "$positional" >&2
		host_tokens=("$positional")
	fi
	if [[ ${#host_tokens[@]} -eq 0 ]]; then
		host_tokens=(auto)
	fi
}

expand_hosts() {
	local token piece
	local -a pieces=()
	local -a split=()
	for token in "${host_tokens[@]}"; do
		[[ -n $token && $token != *, && $token != *$'\n'* ]] || usage_error 'invalid host list'
		IFS=',' read -r -a split <<<"$token"
		for piece in "${split[@]}"; do
			piece=$(trim "$piece")
			[[ -n $piece ]] || usage_error "--host needs a value"
			pieces+=("$piece")
		done
	done
	mode=list
	selected=()
	if [[ ${#pieces[@]} -eq 1 ]]; then
		case ${pieces[0]} in
		auto | all | none)
			mode=${pieces[0]}
			return 0
			;;
		esac
	fi
	for piece in "${pieces[@]}"; do
		case $piece in
		auto | all | none) usage_error "$piece cannot be combined with other hosts" ;;
		claude | codex | grok | agy) add_selected "$piece" ;;
		*) usage_error "unknown host: $piece" ;;
		esac
	done
	[[ ${#selected[@]} -gt 0 ]] || usage_error "--host needs a value"
}

require_hosts() {
	local h
	local -a missing=()
	for h in "${selected[@]}"; do
		if ! command -v "$h" >/dev/null 2>&1; then
			missing+=("$h")
		fi
	done
	if [[ ${#missing[@]} -eq 1 ]]; then
		die "Install the ${missing[0]} CLI and make it available on PATH first."
	fi
	if [[ ${#missing[@]} -gt 1 ]]; then
		die "Install the ${missing[*]} CLIs and make them available on PATH first."
	fi
}

select_auto() {
	local h
	selected=()
	for h in claude codex grok agy; do
		if command -v "$h" >/dev/null 2>&1; then
			selected+=("$h")
		else
			printf 'Skipped %s: %s is not on PATH.\n' "$(host_label "$h")" "$h"
		fi
	done
	if [[ ${#selected[@]} -eq 0 ]]; then
		die "No agent CLI found on PATH. Install claude, codex, grok, or agy, or pass --host for one that is installed."
	fi
}

select_all() {
	selected=(claude codex grok agy)
	require_hosts
}

resolve_hosts() {
	expand_hosts
	case $mode in
	auto) select_auto ;;
	all) select_all ;;
	none) ;;
	list) require_hosts ;;
	*) die "unknown host mode: $mode" ;;
	esac
}

require_python() {
	python3 -c 'import sys; sys.exit(sys.version_info < (3, 9))' || die "Python 3.9 or newer is required."
}

stage_base() {
	local data
	data=${XDG_DATA_HOME:-$HOME/.local/share}
	printf '%s\n' "$data/agent-practices/$plugin_name"
}

canon() {
	local path=$1
	local resolved
	if resolved=$(CDPATH='' cd -P -- "$path" 2>/dev/null && pwd); then
		printf '%s\n' "$resolved"
		return 0
	fi
	printf '%s\n' "$path"
}

same_path() {
	local left right
	left=$(canon "$1")
	right=$(canon "$2")
	[[ $left == "$right" ]]
}

stage_link() {
	printf '%s\n' "$(stage_base)/current"
}

lock_install() {
	local base
	base=$(stage_base)
	mkdir -p -- "${base%/*}"
	exec 9>"$base.lock"
	python3 -c 'import fcntl; fcntl.flock(9, fcntl.LOCK_EX)'
}

join_hosts() {
	local IFS=' '
	printf '%s\n' "${selected[*]}"
}

hosts_cover_all() {
	# Selection contains only distinct supported hosts.
	[[ ${#selected[@]} -eq 4 ]]
}

query_text() {
	local raw=$1
	local mode=$2
	shift 2
	printf '%s\n' "$raw" | python3 "$query_py" "$mode" "$@"
}

claude_market_path() {
	local raw path
	raw=$(claude plugin marketplace list --json) || die "claude plugin marketplace list failed"
	path=$(query_text "$raw" claude-path "$marketplace") || die "cannot read the Claude marketplace list"
	printf '%s\n' "$path"
}

claude_plugin_present() {
	local raw has
	raw=$(claude plugin list --json) || die "claude plugin list failed"
	has=$(query_text "$raw" claude-has "$plugin_id") || die "cannot read the Claude plugin list"
	[[ $has == yes ]]
}

codex_market_root() {
	local raw path
	raw=$(codex plugin marketplace list --json) || die "codex plugin marketplace list failed"
	path=$(query_text "$raw" codex-root "$marketplace") || die "cannot read the Codex marketplace list"
	printf '%s\n' "$path"
}

codex_plugin_present() {
	local raw has
	raw=$(codex plugin list --json) || die "codex plugin list failed"
	has=$(query_text "$raw" codex-has "$plugin_name" "$marketplace") || die "cannot read the Codex plugin list"
	[[ $has == yes ]]
}

grok_count() {
	local raw
	raw=$(grok plugin list --json) || die "grok plugin list failed"
	query_text "$raw" grok-count "$plugin_name"
}

agy_plugin_present() {
	local raw has
	raw=$(agy plugin list --json) || die "agy plugin list failed"
	has=$(query_text "$raw" agy-has "$plugin_name") || die "cannot read the Antigravity plugin list"
	[[ $has == yes ]]
}

point_claude_marketplace() {
	local current staged
	current=$(claude_market_path)
	staged=$(canon "$(stage_link)")
	if [[ -n $current ]] && same_path "$current" "$staged"; then
		claude plugin marketplace update "$marketplace" || die "claude marketplace update failed"
		return 0
	fi
	if [[ -n $current ]]; then
		claude plugin marketplace remove "$marketplace" || die "claude marketplace remove failed"
	fi
	claude plugin marketplace add "$(stage_link)" --scope user || die "claude marketplace add failed"
}

install_claude_plugin() {
	if claude_plugin_present; then
		claude plugin update "$plugin_id" --scope user
	else
		claude plugin install "$plugin_id" --scope user
	fi
}

install_claude() {
	point_claude_marketplace
	install_claude_plugin
	claude_plugin_present || die "claude plugin list does not include $plugin_id"
}

point_codex_marketplace() {
	local current staged
	current=$(codex_market_root)
	staged=$(canon "$(stage_link)")
	if [[ -n $current ]] && same_path "$current" "$staged"; then
		return 0
	fi
	if [[ -n $current ]]; then
		codex plugin marketplace remove "$marketplace" || die "codex marketplace remove failed"
	fi
	codex plugin marketplace add "$(stage_link)" || die "codex marketplace add failed"
}

trust_codex_hooks_if_present() {
	local plugin_dir=$1
	local help
	if [[ ! -f $plugin_dir/hooks/hooks.json && ! -f $plugin_dir/hooks.json ]]; then
		return 0
	fi
	if ! command -v agent-ops >/dev/null 2>&1; then
		printf 'Warning: agent-ops is missing or its trust-codex-hooks lacks --plugin; new Codex sessions may ask to review the %s hooks.\n' "$plugin_id" >&2
		return 0
	fi
	# A missing or failing --help means the trust command is not usable.
	if ! help=$(agent-ops trust-codex-hooks --help 2>/dev/null); then
		help=
	fi
	case $help in
	*--plugin*)
		agent-ops trust-codex-hooks --plugin "$plugin_id" || die "agent-ops could not trust the $plugin_id Codex hooks"
		;;
	*)
		printf 'Warning: agent-ops is missing or its trust-codex-hooks lacks --plugin; new Codex sessions may ask to review the %s hooks.\n' "$plugin_id" >&2
		;;
	esac
}

install_codex() {
	local plugin_dir
	plugin_dir=$(stage_link)/plugin
	point_codex_marketplace
	codex plugin add "$plugin_id" || die "codex could not install $plugin_id"
	trust_codex_hooks_if_present "$plugin_dir"
	codex_plugin_present || die "codex plugin list does not include $plugin_id"
}

uninstall_grok_matches() {
	local count remaining
	count=$(grok_count)
	while ((count > 0)); do
		grok plugin uninstall "$plugin_name" --confirm --keep-data || die "grok plugin uninstall failed"
		remaining=$(grok_count)
		((remaining < count)) || die "grok did not remove $plugin_name"
		count=$remaining
	done
}

install_grok() {
	uninstall_grok_matches
	grok plugin install "$(stage_link)/plugin" --trust || die "grok plugin install failed"
	local count
	count=$(grok_count)
	[[ $count == 1 ]] || die "grok lists $count copies of $plugin_name"
}

install_agy() {
	local plugin_dir
	plugin_dir=$(stage_link)/plugin
	agy plugin validate --strict "$plugin_dir" || die "agy plugin validate --strict failed"
	agy plugin install "$plugin_dir" || die "agy plugin install failed"
	agy_plugin_present || die "agy plugin list does not include $plugin_name"
}

install_one() {
	case $1 in
	claude) install_claude ;;
	codex) install_codex ;;
	grok) install_grok ;;
	agy) install_agy ;;
	*) die "unknown host: $1" ;;
	esac
}

uninstall_claude() {
	local current
	if claude_plugin_present; then
		claude plugin uninstall "$plugin_id" --scope user || die "claude plugin uninstall failed"
	fi
	current=$(claude_market_path)
	if [[ -n $current ]]; then
		claude plugin marketplace remove "$marketplace" || die "claude marketplace remove failed"
	fi
}

uninstall_codex() {
	local current
	if codex_plugin_present; then
		codex plugin remove "$plugin_id" || die "codex plugin remove failed"
	fi
	current=$(codex_market_root)
	if [[ -n $current ]]; then
		codex plugin marketplace remove "$marketplace" || die "codex marketplace remove failed"
	fi
}

uninstall_agy() {
	if agy_plugin_present; then
		agy plugin uninstall "$plugin_name" || die "agy plugin uninstall failed"
	fi
}

uninstall_one() {
	case $1 in
	claude) uninstall_claude ;;
	codex) uninstall_codex ;;
	grok) uninstall_grok_matches ;;
	agy) uninstall_agy ;;
	*) die "unknown host: $1" ;;
	esac
}

print_install_plan() {
	local stage
	stage=$(stage_link)
	case $1 in
	claude)
		printf 'dry-run: claude plugin marketplace add %s --scope user\n' "$stage"
		printf 'dry-run: claude plugin install %s --scope user\n' "$plugin_id"
		;;
	codex)
		printf 'dry-run: codex plugin marketplace add %s\n' "$stage"
		printf 'dry-run: codex plugin add %s\n' "$plugin_id"
		;;
	grok)
		printf 'dry-run: grok plugin uninstall existing %s\n' "$plugin_name"
		printf 'dry-run: grok plugin install %s --trust\n' "$stage/plugin"
		;;
	agy)
		printf 'dry-run: agy plugin validate --strict %s\n' "$stage/plugin"
		printf 'dry-run: agy plugin install %s\n' "$stage/plugin"
		;;
	*) die "unknown host: $1" ;;
	esac
}

print_uninstall_plan() {
	local h
	if [[ $mode == none ]]; then
		printf '%s\n' "dry-run: skip host registration"
		return 0
	fi
	for h in "${selected[@]}"; do
		printf 'dry-run: uninstall %s\n' "$h"
	done
}

print_plan() {
	local h
	if [[ $uninstall -eq 1 ]]; then
		print_uninstall_plan
		if hosts_cover_all; then printf 'dry-run: remove %s\n' "$(stage_base)"; fi
		return 0
	fi
	printf 'dry-run: stage %s\n' "$(stage_link)"
	if [[ $mode == none ]]; then
		printf '%s\n' "dry-run: skip host registration"
		return 0
	fi
	for h in "${selected[@]}"; do
		print_install_plan "$h"
	done
}

remove_stage_if_full() {
	hosts_cover_all || return 0
	rm -rf -- "$(stage_base)"
}

do_uninstall() {
	local h
	if [[ $mode == none ]]; then
		printf '%s\n' "Host registration skipped."
		return 0
	fi
	require_python
	lock_install
	for h in "${selected[@]}"; do
		uninstall_one "$h" 9>&-
	done
	remove_stage_if_full
	printf 'Uninstalled agent-practice-architecture for: %s\n' "$(join_hosts)"
}

do_install() {
	local h stage
	require_python
	lock_install
	python3 "$root/scripts/install_stage.py" "$root" "$(stage_base)"
	stage=$(stage_link)
	printf 'Staged plugin: %s\n' "$stage/plugin"
	if [[ $mode == none ]]; then
		printf '%s\n' "Host registration skipped."
		return 0
	fi
	for h in "${selected[@]}"; do
		install_one "$h" 9>&-
	done
	printf 'Installed agent-practice-architecture for: %s\n' "$(join_hosts)"
}

main() {
	parse_args "$@"
	[[ ${HOME:-} == /* ]] || die "HOME must be an absolute path"
	[[ -z ${XDG_DATA_HOME:-} || $XDG_DATA_HOME == /* ]] || die "XDG_DATA_HOME must be an absolute path"
	resolve_hosts
	if [[ $dry_run -eq 1 ]]; then
		print_plan
		exit 0
	fi
	if [[ $uninstall -eq 1 ]]; then
		do_uninstall
		exit 0
	fi
	do_install
}

main "$@"
