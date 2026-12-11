# shellcheck shell=bash disable=SC2154
test_all_fails_before_mutation() {
	new_work claude,codex,grok
	assert_status 1 --host all
	grep -q 'Install the agy CLI and make it available on PATH first.' "$work/err" || fail "all did not name the missing agy CLI"
	[[ ! -e $xdg/agent-practices/agent-practice-architecture ]]
	[[ ! -e $state/log ]]
	pass "all fails fast when a host is missing"
}

test_none_skips_host_clis() {
	new_work claude,codex,grok,agy
	assert_status 0 --host none
	grep -q 'Host registration skipped.' "$work/out" || fail "none did not skip host registration"
	[[ ! -e $state/log ]]
	[[ -f $(stage_plugin)/.antigravity-plugin/plugin.json ]]
	pass "none skips host CLIs"
}

test_invalid_flags_exit_2() {
	new_work claude
	assert_status 2 --host claude,
	assert_status 2 --host "" --host claude
	assert_status 2 --host nope
	assert_status 2 --bogus
	assert_status 2 --host auto,claude
	assert_status 2 claude extra
	[[ ! -e $xdg/agent-practices ]]
	pass "invalid flags exit 2"
}

test_positional_alias() {
	new_work claude
	assert_status 0 claude
	grep -q 'positional host is deprecated; use --host claude' "$work/err"
	grep -q 'Installed agent-practice-architecture for: claude' "$work/out"
	assert_no_cmd codex
	pass "positional host remains a deprecated alias"
}

test_help_and_other_directory() {
	new_work ""
	assert_status 0 --help
	grep -q -- '--host' "$work/out"
	(cd /tmp && sh "$root/install.sh" --dry-run --host none >"$work/out" 2>"$work/err")
	grep -q 'dry-run: skip host registration' "$work/out"
	[[ ! -e $xdg/agent-practices ]]
	pass "help and a foreign working directory"
}

test_repeatable_host() {
	new_work claude,grok
	assert_status 0 --host claude --host grok
	grep -q 'Installed agent-practice-architecture for: claude grok' "$work/out"
	assert_no_cmd codex
	assert_no_cmd agy
	pass "repeatable --host"
}

test_auto_detects_only_present_hosts() {
	new_work claude,grok
	assert_status 0 --host auto
	grep -q 'Skipped Codex: codex is not on PATH.' "$work/out"
	grep -q 'Skipped Antigravity (agy): agy is not on PATH.' "$work/out"
	grep -q 'Installed agent-practice-architecture for: claude grok' "$work/out"
	assert_log_count 1 claude plugin marketplace add "$(stage_link)" --scope user
	assert_no_cmd codex
	assert_no_cmd agy
	[[ -f $(stage_plugin)/.antigravity-plugin/plugin.json ]]
	pass "auto installs only detected hosts"
}

test_old_bash_is_refused() {
	new_work ""
	cat >"$bin/bash" <<'EOF'
#!/bin/sh
exit 1
EOF
	PATH="/usr/bin:/bin:$origin_path" chmod 755 "$bin/bash"
	assert_status 1 --dry-run --host none
	grep -q 'bash 4.2 or newer is required' "$work/err"
	[[ ! -e $xdg/agent-practices ]]
	pass "bash older than 4.2 is refused"
}

test_just_install_delegates() {
	[[ -n $real_just ]] || fail "just is not on PATH"
	new_work ""
	export PATH="$origin_path"
	(cd "$root" && "$real_just" install --dry-run --host none >"$work/out" 2>"$work/err") || fail "just install failed: $(cat "$work/err")"
	grep -q 'dry-run: skip host registration' "$work/out"
	[[ ! -e $xdg/agent-practices ]]
	pass "just install delegates to install.sh"
}
