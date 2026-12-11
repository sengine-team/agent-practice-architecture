# shellcheck shell=bash
test_agy_validate_strict() {
	[[ -n $real_agy || ${CI:-} != true ]] || printf '%s\n' "SKIP agy plugin validate --strict: the agy host binary is not on PATH"
	[[ -n $real_agy || ${CI:-} != true ]] || return 0
	[[ -n $real_agy ]] || fail "agy is not on PATH"
	new_work ""
	assert_status 0 --host none
	"$real_agy" plugin validate --strict "$(stage_plugin)" >"$work/agy.out" 2>"$work/agy.err" || fail "agy validate failed: $(cat "$work/agy.err" "$work/agy.out")"
	pass "agy plugin validate --strict passes on the staged plugin"
}

test_stage_failure_leaves_current() {
	new_work ""
	assert_status 0 --host none
	local before copy status=0 first second first_status=0 second_status=0
	before=$(link_target "$(stage_link)")
	copy=$work/copied
	mkdir -p "$copy/.agents"
	cp -R "$root"/{install.sh,scripts,plugin,.claude-plugin} "$copy"
	cp -R "$root/.agents/plugins" "$copy/.agents/"
	sh "$copy/install.sh" --host none
	[[ $(link_target "$(stage_link)") == "$before" ]] || fail "same content changed current"
	printf 'changed\n' >>"$copy/plugin/LICENSE"
	sh "$copy/install.sh" --host none
	[[ $(link_target "$(stage_link)") != "$before" ]] || fail "changed source did not republish"
	before=$(link_target "$(stage_link)")
	sh "$copy/install.sh" --host none &
	first=$!
	sh "$copy/install.sh" --host none &
	second=$!
	wait "$first" || first_status=$?
	wait "$second" || second_status=$?
	[[ $first_status -eq 0 && $second_status -eq 0 ]] || fail "concurrent statuses $first_status $second_status"
	[[ $(link_target "$(stage_link)") == "$before" ]] || fail "concurrent install changed current"
	rm "$copy/.claude-plugin/marketplace.json"
	sh "$copy/install.sh" --host none >"$work/out" 2>"$work/err" || status=$?
	[[ $status -eq 1 ]] || fail "incomplete source status $status; stderr=$(cat "$work/err")"
	grep -q 'cannot publish the staged plugin' "$work/err" || fail "incomplete source missed the publish error; stderr=$(cat "$work/err")"
	[[ $(link_target "$(stage_link)") == "$before" ]] || fail "incomplete source changed current"
	pass "moved checkout reuses build and failed snapshot preserves current"
}
