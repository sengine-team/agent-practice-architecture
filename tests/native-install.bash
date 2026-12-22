#!/usr/bin/env bash
set -euo pipefail # Supply native CLI directories on NATIVE_HOST_PATH, including system utilities.
root=$(cd -- "$(dirname -- "$0")/.." && pwd -P)
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
mkdir -p "$work/home" "$work/checkout"
cp -R "$root"/{install.sh,scripts,plugin,.claude-plugin} "$work/checkout/"
mkdir "$work/checkout/.agents"
cp -R "$root/.agents/plugins" "$work/checkout/.agents/"
cd "$work"
native() {
	env -i HOME="$work/home" PATH="${NATIVE_HOST_PATH:?set NATIVE_HOST_PATH to native CLI directories and system utilities}" TERM=dumb "$@"
}

name=agent-practice-architecture
base=$work/home/.local/share/agent-practices/$name
check_hosts() {
	local n=$1
	native claude plugin list --json | jq -e --arg id "$name@$name-local" --argjson n "$n" \
		'[.[] | select(.id == $id and .scope == "user")] | length == $n and all(.enabled)' >/dev/null
	native codex plugin list --json | jq -e --arg id "$name@$name-local" --argjson n "$n" \
		'[.installed[] | select(.pluginId == $id)] | length == $n and all(.enabled)' >/dev/null
	native grok plugin list --json | jq -e --arg name "$name" --argjson n "$n" \
		'[.[] | select(.name == $name)] | length == $n' >/dev/null
	native agy plugin list --json | jq -e --arg name "$name" --argjson n "$n" \
		'[.[] | select(.name == $name)] | length == $n and all(.enabled and (.skills | length == 11))' >/dev/null
}
native ./checkout/install.sh --host all
check_hosts 1
version=$(readlink "$base/current")
native agy plugin validate --strict "$base/current/plugin"
native grok plugin install "$work/checkout/plugin" --trust
native grok plugin list --json | jq -e --arg name "$name" '[.[] | select(.name == $name)] | length == 2' >/dev/null
native ./checkout/install.sh --host all
check_hosts 1
mv checkout 'moved checkout'
native './moved checkout/install.sh' --host all
check_hosts 1
[[ $(readlink "$base/current") == "$version" ]]
skill=skills/decision-records/SKILL.md # A content change with the same manifest version must reach every host cache.
printf '\nUpdated from moved checkout.\n' >>"moved checkout/plugin/$skill"
native './moved checkout/install.sh' --host all
check_hosts 1
[[ $(readlink "$base/current") != "$version" ]]
claude_path=$(native claude plugin list --json | jq -er --arg id "$name@$name-local" '.[] | select(.id == $id) | .readFromFolder // .installPath')
grok_path=$(native grok plugin list --json | jq -er --arg name "$name" '.[] | select(.name == $name).path')
agy_path=$(native agy plugin list --json | jq -er --arg name "$name" '.[] | select(.name == $name).path')
for location in "$claude_path" "$grok_path" "$agy_path" "$work/home/.codex/plugins/cache/$name-local/$name/"*; do
	cmp "moved checkout/plugin/$skill" "$location/$skill"
done
native './moved checkout/install.sh' --uninstall --host all
check_hosts 0
native claude plugin marketplace list --json | jq -e --arg m "$name-local" 'all(.name != $m)' >/dev/null
native codex plugin marketplace list --json | jq -e --arg m "$name-local" '.marketplaces | all(.name != $m)' >/dev/null
[[ ! -e $base ]]
printf '%s\n' "PASS four native hosts: install, duplicate cleanup, repeat, moved checkout, strict validation and uninstall"
