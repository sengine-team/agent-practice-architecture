# shellcheck shell=bash
test_double_run_is_idempotent() {
	new_work claude,codex,grok,agy
	assert_status 0 --host all
	assert_status 0 --host all
	assert_log_count 1 claude plugin marketplace add "$(stage_link)" --scope user
	assert_log_count 1 claude plugin marketplace update "$marketplace_name"
	assert_log_count 1 codex plugin marketplace add "$(stage_link)"
	[[ $(grok_named) -eq 1 ]] || fail "double-run registered Grok more than once"
	pass "double-run is idempotent"
}

test_replace_stale_marketplace() {
	new_work claude,codex,grok,agy
	python3 - "$state" <<'PY' || fail "could not seed stale marketplaces"
import json
import sys
from pathlib import Path

state = Path(sys.argv[1])
(state / "claude-markets.json").write_text(
    json.dumps([{"name": "agent-practice-architecture-local", "path": "/old/checkout"}]),
    encoding="utf-8",
)
(state / "codex-markets.json").write_text(
    json.dumps([{"name": "agent-practice-architecture-local", "root": "/old/checkout"}]),
    encoding="utf-8",
)
(state / "grok.json").write_text(
    json.dumps(
        [
            {"name": "agent-practice-architecture", "repo_key": "plugin-aaa", "path": "/old/a"},
            {"name": "agent-practice-architecture", "repo_key": "plugin-bbb", "path": "/old/b"},
            {"name": "other-plugin", "repo_key": "plugin-ccc", "path": "/other"},
        ]
    ),
    encoding="utf-8",
)
PY
	local copy=$work/other-checkout
	mkdir -p -- "$copy"
	(cd "$copy" && sh "$root/install.sh" --host all >"$work/out" 2>"$work/err") || fail "stale reinstall failed: $(cat "$work/err")"
	assert_log_count 1 claude plugin marketplace remove "$marketplace_name"
	assert_log_count 1 claude plugin marketplace add "$(stage_link)" --scope user
	assert_log_count 1 codex plugin marketplace remove "$marketplace_name"
	assert_log_count 1 codex plugin marketplace add "$(stage_link)"
	assert_log_count 2 grok plugin uninstall agent-practice-architecture --confirm --keep-data
	[[ $(grok_named) -eq 1 ]] || fail "stale reinstall did not keep one Grok plugin"
	python3 -c '
import json, os
from pathlib import Path
rows = json.loads((Path(os.environ["STUB_STATE"]) / "grok.json").read_text())
assert any(row.get("name") == "other-plugin" for row in rows)
' || fail "other-plugin was not preserved"
	pass "reinstall replaces a marketplace that points elsewhere"
}

test_grok_preserves_shared_repository() {
	new_work grok
	printf '%s\n' '[{"name":"agent-practice-architecture","repo_key":"shared"},{"name":"other","repo_key":"shared"}]' >"$state/grok.json"
	assert_status 1 --host grok
	assert_log_count "$(log_count grok plugin list --json)" grok
	grep -q 'another Grok plugin shares' "$work/err" || fail "shared Grok repository was not preserved"
	pass "Grok preserves other plugins sharing a repository"
}

test_dry_run_mutates_nothing() {
	new_work claude,codex,grok,agy
	local before after
	: >"$work/out"
	: >"$work/err"
	before=$(find "$home" "$xdg" "$state" -print | sort)
	assert_status 0 --dry-run --host all
	after=$(find "$home" "$xdg" "$state" -print | sort)
	[[ $before == "$after" ]] || fail "dry-run changed HOME or XDG state"
	grep -q 'dry-run: stage ' "$work/out" || fail "dry-run did not print the stage plan"
	grep -q 'dry-run: agy plugin validate --strict ' "$work/out" || fail "dry-run did not print agy validation"
	[[ ! -e $state/log ]]
	pass "dry-run mutates nothing"
}

test_uninstall_removes_only_this_repo() {
	new_work claude,codex,grok,agy
	assert_status 0 --host all
	mkdir -p -- "$xdg/agent-practices/other-repo" "$home/.codex"
	printf '%s\n' keep >"$xdg/agent-practices/other-repo/keep"
	printf '%s\n' 'model = "keep"' >"$home/.codex/config.toml"
	assert_status 0 --uninstall --host all
	[[ ! -e $xdg/agent-practices/agent-practice-architecture ]] || fail "uninstall left this repo in place"
	[[ $(cat "$xdg/agent-practices/other-repo/keep") == keep ]] || fail "uninstall removed another repo"
	[[ $(cat "$home/.codex/config.toml") == 'model = "keep"' ]] || fail "uninstall changed Codex config"
	assert_log_count 1 claude plugin marketplace remove "$marketplace_name"
	assert_log_count 1 agy plugin uninstall agent-practice-architecture
	pass "uninstall removes only this repo"
}
