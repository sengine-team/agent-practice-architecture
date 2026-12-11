# shellcheck shell=bash
test_agy_validate_strict() {
	[[ -n $real_agy || ${CI:-} != true ]] || printf '%s\n' "SKIP agy plugin validate --strict: the agy host binary is not on PATH"
	[[ -n $real_agy || ${CI:-} != true ]] || return 0
	[[ -n $real_agy ]] || fail "agy is not on PATH"
	new_work ""
	assert_status 0 --host none
	"$real_agy" plugin validate --strict "$(stage_plugin)" >"$work/agy.out" 2>"$work/agy.err"
	pass "agy plugin validate --strict passes on the staged plugin"
}

test_stage_failure_leaves_current() {
	new_work ""
	assert_status 0 --host none
	local before copy
	before=$(link_target "$(stage_link)")
	copy=$work/copied
	mkdir -p "$copy/.agents"
	cp -R "$root"/{install.sh,scripts,plugin,.claude-plugin} "$copy"
	cp -R "$root/.agents/plugins" "$copy/.agents/"
	sh "$copy/install.sh" --host none
	[[ $(link_target "$(stage_link)") == "$before" ]]
	printf 'changed\n' >>"$copy/plugin/LICENSE"
	sh "$copy/install.sh" --host none
	[[ $(link_target "$(stage_link)") != "$before" ]]
	before=$(link_target "$(stage_link)")
	sh "$copy/install.sh" --host none &
	local first=$!
	sh "$copy/install.sh" --host none &
	local second=$!
	wait "$first"
	wait "$second"
	[[ $(link_target "$(stage_link)") == "$before" ]]
	rm "$copy/.claude-plugin/marketplace.json"
	if sh "$copy/install.sh" --host none; then fail "incomplete source accepted"; fi
	[[ $(link_target "$(stage_link)") == "$before" ]]
	pass "moved checkout reuses build and failed snapshot preserves current"
}
