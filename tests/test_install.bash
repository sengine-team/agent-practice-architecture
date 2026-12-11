#!/usr/bin/env bash
# Stubbed host-CLI tests for the unified installer. Each case uses a private HOME.
set -euo pipefail

root=$(CDPATH='' cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
origin_path=$PATH
mktemp_bin=$(PATH="/usr/bin:/bin:$origin_path" command -v mktemp)
real_agy=
real_just=
if found=$(PATH="$origin_path" command -v agy); then
	real_agy=$found
fi
if found=$(PATH="$origin_path" command -v just); then
	real_just=$found
fi
work=

fail() {
	printf 'FAIL %s\n' "$*" >&2
	if [[ -n ${work:-} ]]; then
		printf 'work directory: %s\n' "$work" >&2
	fi
	exit 1
}

pass() {
	printf 'PASS %s\n' "$1"
	rm -rf -- "$work"
	work=
}

tool_link() {
	local name=$1
	local found
	found=$(PATH="/usr/bin:/bin:$origin_path" command -v "$name") || fail "missing tool $name"
	ln -sfn "$found" "$tools/$name"
}

new_work() {
	local present=$1
	export PATH="/usr/bin:/bin:$origin_path"
	work=$("$mktemp_bin" -d)
	home=$work/home
	xdg=$work/xdg
	bin=$work/bin
	tools=$work/tools
	state=$work/state
	mkdir -p -- "$home" "$xdg" "$bin" "$tools" "$state"
	export HOME=$home
	export XDG_DATA_HOME=$xdg
	export XDG_CONFIG_HOME=$work/config
	export XDG_STATE_HOME=$work/xdg-state
	export STUB_STATE=$state
	if [[ -v CODEX_HOME ]]; then
		unset CODEX_HOME
	fi
	mkdir -p -- "$XDG_CONFIG_HOME" "$XDG_STATE_HOME"
	tool_link python3
	tool_link bash
	tool_link sh
	tool_link dirname
	tool_link find
	tool_link xargs
	tool_link sort
	tool_link sha256sum
	tool_link cp
	tool_link mv
	tool_link mkdir
	tool_link ln
	tool_link mktemp
	tool_link rm
	tool_link cat
	tool_link grep
	tool_link sed
	cat >"$bin/host-stub" <<'PY'
#!/usr/bin/env python3
import json
import os
import sys
from pathlib import Path

state = Path(os.environ["STUB_STATE"])
log = state / "log"
name = Path(sys.argv[0]).name
args = sys.argv[1:]
with log.open("a", encoding="utf-8") as handle:
    handle.write(json.dumps({"cmd": name, "args": args}) + "\n")


def load(path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def save(path, data):
    path.write_text(json.dumps(data), encoding="utf-8")


def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)


market = "agent-practice-architecture-local"
plugin = "agent-practice-architecture"
plugin_id = plugin + "@" + market


def claude():
    if args[:3] == ["plugin", "marketplace", "list"] and args[-1:] == ["--json"]:
        print(json.dumps(load(state / "claude-markets.json", [])))
        return
    if args[:3] == ["plugin", "marketplace", "add"]:
        path = args[3]
        rows = load(state / "claude-markets.json", [])
        if any(row.get("name") == market for row in rows):
            fail("claude marketplace already exists")
        rows.append({"name": market, "path": path})
        save(state / "claude-markets.json", rows)
        return
    if args[:3] == ["plugin", "marketplace", "remove"] and args[3:] == [market]:
        rows = load(state / "claude-markets.json", [])
        if not any(row.get("name") == market for row in rows):
            fail("claude marketplace is absent")
        save(state / "claude-markets.json", [row for row in rows if row.get("name") != market])
        return
    if args[:3] == ["plugin", "marketplace", "update"] and args[3:] == [market]:
        rows = load(state / "claude-markets.json", [])
        if not any(row.get("name") == market for row in rows):
            fail("claude marketplace is absent")
        return
    if args[:2] == ["plugin", "install"] and plugin_id in args:
        if (state / "claude-installed").exists():
            fail("claude plugin already installed")
        (state / "claude-installed").write_text("1", encoding="utf-8")
        return
    if args[:2] == ["plugin", "update"] and plugin_id in args:
        (state / "claude-installed").write_text("1", encoding="utf-8")
        return
    if args[:2] == ["plugin", "list"] and "--json" in args:
        if (state / "claude-installed").exists():
            print(json.dumps([{"id": plugin_id}]))
        else:
            print("[]")
        return
    if args[:2] == ["plugin", "uninstall"] and plugin_id in args:
        if not (state / "claude-installed").exists():
            fail("claude plugin is absent")
        (state / "claude-installed").unlink()
        return
    fail("unexpected claude args: " + " ".join(args))


def codex():
    if args[:3] == ["plugin", "marketplace", "list"] and "--json" in args:
        print(json.dumps({"marketplaces": load(state / "codex-markets.json", [])}))
        return
    if args[:3] == ["plugin", "marketplace", "add"]:
        path = args[3]
        rows = load(state / "codex-markets.json", [])
        if any(row.get("name") == market for row in rows):
            fail("codex marketplace already exists")
        rows.append({"name": market, "root": path})
        save(state / "codex-markets.json", rows)
        return
    if args[:3] == ["plugin", "marketplace", "remove"] and args[3:] == [market]:
        rows = load(state / "codex-markets.json", [])
        if not any(row.get("name") == market for row in rows):
            fail("codex marketplace is absent")
        save(state / "codex-markets.json", [row for row in rows if row.get("name") != market])
        return
    if args[:2] == ["plugin", "add"] and plugin_id in args:
        (state / "codex-installed").write_text("1", encoding="utf-8")
        return
    if args[:2] == ["plugin", "list"] and "--json" in args:
        installed = []
        if (state / "codex-installed").exists():
            installed.append({"name": plugin, "marketplaceName": market})
        print(json.dumps({"installed": installed}))
        return
    if args[:2] == ["plugin", "remove"] and plugin_id in args:
        if not (state / "codex-installed").exists():
            fail("codex plugin is absent")
        (state / "codex-installed").unlink()
        return
    fail("unexpected codex args: " + " ".join(args))


def grok():
    if args[:2] == ["plugin", "list"] and "--json" in args:
        print(json.dumps(load(state / "grok.json", [])))
        return
    if args[:2] == ["plugin", "uninstall"] and "--confirm" in args:
        key = args[2]
        rows = load(state / "grok.json", [])
        kept = []
        removed = False
        for row in rows:
            if not removed and (row.get("repo_key") == key or row.get("name") == key):
                removed = True
                continue
            kept.append(row)
        if not removed:
            fail("grok entry is absent: " + key)
        save(state / "grok.json", kept)
        return
    if args[:2] == ["plugin", "install"] and "--trust" in args:
        rows = load(state / "grok.json", [])
        rows.append(
            {
                "name": plugin,
                "repo_key": "plugin-" + str(len(rows) + 1),
                "path": args[2],
            }
        )
        save(state / "grok.json", rows)
        return
    fail("unexpected grok args: " + " ".join(args))


def agy():
    if args[:3] == ["plugin", "validate", "--strict"]:
        target = Path(args[3])
        manifest = target / ".antigravity-plugin" / "plugin.json"
        if not manifest.is_file():
            fail("missing " + str(manifest))
        return
    if args[:2] == ["plugin", "install"]:
        save(state / "agy.json", [{"name": plugin, "path": args[2]}])
        return
    if args[:2] == ["plugin", "list"] and "--json" in args:
        print(json.dumps(load(state / "agy.json", [])))
        return
    if args[:2] == ["plugin", "uninstall"] and args[2:] == [plugin]:
        rows = load(state / "agy.json", [])
        if not any(row.get("name") == plugin for row in rows):
            fail("agy plugin is absent")
        save(state / "agy.json", [row for row in rows if row.get("name") != plugin])
        return
    fail("unexpected agy args: " + " ".join(args))


{"claude": claude, "codex": codex, "grok": grok, "agy": agy}[name]()
PY
	chmod 755 "$bin/host-stub"
	local host
	local IFS=','
	for host in $present; do
		[[ -n $host ]] || continue
		ln -sfn host-stub "$bin/$host"
	done
	export PATH="$bin:$tools"
}

run_install() {
	sh "$root/install.sh" "$@"
}

assert_status() {
	local want=$1
	shift
	local status
	set +e
	run_install "$@" >"$work/out" 2>"$work/err"
	status=$?
	set -e
	[[ $status -eq $want ]] || fail "exit $status, want $want; stderr=$(cat "$work/err")"
}

log_rows() {
	python3 - "$state/log" <<'PY'
import json
import sys

path = sys.argv[1]
try:
    text = open(path, encoding="utf-8").read().splitlines()
except FileNotFoundError:
    text = []
for line in text:
    if line.strip():
        print(json.dumps(json.loads(line)))
PY
}

assert_log_count() {
	local want=$1
	local cmd=$2
	shift 2
	local got
	got=$(log_rows | python3 -c '
import json, sys
want_cmd = sys.argv[1]
want_args = sys.argv[2:]
count = 0
for line in sys.stdin:
    row = json.loads(line)
    if row["cmd"] == want_cmd and row["args"] == want_args:
        count += 1
print(count)
' "$cmd" "$@")
	[[ $got == "$want" ]] || fail "log $cmd $* count $got, want $want"
}

assert_no_cmd() {
	local cmd=$1
	local got
	got=$(log_rows | python3 -c '
import json, sys
cmd = sys.argv[1]
count = 0
for line in sys.stdin:
    row = json.loads(line)
    if row["cmd"] == cmd:
        count += 1
print(count)
' "$cmd")
	[[ $got == 0 ]] || fail "$cmd was called $got times"
}

stage_plugin() {
	printf '%s\n' "$xdg/agent-practices/agent-practice-architecture/current/plugin"
}

grok_named() {
	python3 -c '
import json, os
from pathlib import Path
path = Path(os.environ["STUB_STATE"]) / "grok.json"
rows = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
print(sum(1 for row in rows if row.get("name") == "agent-practice-architecture"))
'
}

test_all_fails_before_mutation() {
	new_work claude,codex,grok
	assert_status 1 --host all
	grep -q 'Install the agy CLI and make it available on PATH first.' "$work/err"
	[[ ! -e $xdg/agent-practices/agent-practice-architecture ]]
	[[ ! -e $state/log ]]
	pass "all fails fast when a host is missing"
}

test_none_skips_host_clis() {
	new_work claude,codex,grok,agy
	assert_status 0 --host none
	grep -q 'Host registration skipped.' "$work/out"
	[[ ! -e $state/log ]]
	[[ -f $(stage_plugin)/.antigravity-plugin/plugin.json ]]
	pass "none skips host CLIs"
}

test_double_run_is_idempotent() {
	new_work claude,codex,grok,agy
	assert_status 0 --host all
	assert_status 0 --host all
	assert_log_count 1 claude plugin marketplace add "$(stage_link)" --scope user
	assert_log_count 1 claude plugin marketplace update "$marketplace_name"
	assert_log_count 1 codex plugin marketplace add "$(stage_link)"
	[[ $(grok_named) -eq 1 ]]
	pass "double-run is idempotent"
}

stage_link() {
	printf '%s\n' "$xdg/agent-practices/agent-practice-architecture/current"
}

marketplace_name=agent-practice-architecture-local

test_reinstall_from_new_path_replaces_marketplace() {
	new_work claude,codex,grok,agy
	python3 - "$state" <<'PY'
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
	copy=$work/other-checkout
	mkdir -p -- "$copy"
	# The installer reads the script's own checkout, so a second directory only
	# changes the working directory. Seeded marketplace paths are the old source.
	(cd "$copy" && sh "$root/install.sh" --host all >"$work/out" 2>"$work/err")
	assert_log_count 1 claude plugin marketplace remove "$marketplace_name"
	assert_log_count 1 claude plugin marketplace add "$(stage_link)" --scope user
	assert_log_count 1 codex plugin marketplace remove "$marketplace_name"
	assert_log_count 1 codex plugin marketplace add "$(stage_link)"
	assert_log_count 1 grok plugin uninstall plugin-aaa --confirm
	assert_log_count 1 grok plugin uninstall plugin-bbb --confirm
	[[ $(grok_named) -eq 1 ]]
	python3 -c '
import json, os
from pathlib import Path
rows = json.loads((Path(os.environ["STUB_STATE"]) / "grok.json").read_text())
assert any(row.get("name") == "other-plugin" for row in rows)
'
	pass "reinstall replaces a marketplace that points elsewhere"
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
	grep -q 'dry-run: stage ' "$work/out"
	grep -q 'dry-run: agy plugin validate --strict ' "$work/out"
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
	[[ ! -e $xdg/agent-practices/agent-practice-architecture ]]
	[[ $(cat "$xdg/agent-practices/other-repo/keep") == keep ]]
	[[ $(cat "$home/.codex/config.toml") == 'model = "keep"' ]]
	assert_log_count 1 claude plugin marketplace remove "$marketplace_name"
	assert_log_count 1 agy plugin uninstall agent-practice-architecture
	pass "uninstall removes only this repo"
}

test_invalid_flags_exit_2() {
	new_work claude
	assert_status 2 --host nope
	assert_status 2 --bogus
	assert_status 2 --host auto,claude
	assert_status 2 claude extra
	[[ ! -e $xdg/agent-practices ]]
	pass "invalid flags exit 2"
}

test_agy_validate_strict() {
	new_work ""
	[[ -n $real_agy ]] || fail "agy is not on PATH"
	assert_status 0 --host none
	"$real_agy" plugin validate --strict "$(stage_plugin)" >"$work/agy.out" 2>"$work/agy.err"
	pass "agy plugin validate --strict passes on the staged plugin"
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

link_target() {
	PATH="/usr/bin:/bin:$origin_path" readlink -- "$1"
}

write_failing_tool() {
	local name=$1
	rm -f -- "$tools/$name"
	cat >"$tools/$name" <<'EOF'
#!/bin/sh
printf '%s\n' 'tool failed' >&2
exit 1
EOF
	PATH="/usr/bin:/bin:$origin_path" chmod 755 "$tools/$name"
}

test_stage_failure_leaves_current() {
	local current before
	new_work ""
	write_failing_tool sha256sum
	assert_status 1 --host none
	grep -q 'cannot hash the plugin tree' "$work/err"
	[[ ! -e $xdg/agent-practices ]]
	tool_link sha256sum
	assert_status 0 --host none
	current=$xdg/agent-practices/agent-practice-architecture/current
	before=$(link_target "$current")
	[[ -n $before ]]
	write_failing_tool sha256sum
	assert_status 1 --host none
	grep -q 'cannot hash the plugin tree' "$work/err"
	[[ $(link_target "$current") == "$before" ]]
	[[ ! -e $xdg/agent-practices/agent-practice-architecture/current.next ]]
	tool_link sha256sum
	assert_status 0 --host none
	write_failing_tool mv
	rm -f -- "$tools/python3"
	assert_status 1 --host none
	grep -q 'cannot publish the staged plugin' "$work/err"
	[[ $(link_target "$current") == "$before" ]]
	[[ ! -e $xdg/agent-practices/agent-practice-architecture/current.next ]]
	tool_link mv
	tool_link python3
	write_failing_tool mv
	assert_status 0 --host none
	[[ $(link_target "$current") == "$before" ]]
	[[ ! -e $xdg/agent-practices/agent-practice-architecture/current.next ]]
	pass "stage failure leaves current unchanged"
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
	# just may be a mise shim that needs the original PATH. --host none does not call host CLIs.
	export PATH="$origin_path"
	if ! (cd "$root" && "$real_just" install --dry-run --host none >"$work/out" 2>"$work/err"); then
		cat "$work/err" >&2
		fail "just install failed"
	fi
	grep -q 'dry-run: skip host registration' "$work/out"
	[[ ! -e $xdg/agent-practices ]]
	pass "just install delegates to install.sh"
}

test_auto_detects_only_present_hosts
test_all_fails_before_mutation
test_none_skips_host_clis
test_double_run_is_idempotent
test_reinstall_from_new_path_replaces_marketplace
test_dry_run_mutates_nothing
test_uninstall_removes_only_this_repo
test_invalid_flags_exit_2
test_agy_validate_strict
test_positional_alias
test_help_and_other_directory
test_repeatable_host
test_stage_failure_leaves_current
test_old_bash_is_refused
test_just_install_delegates
printf '%s\n' "all installer tests passed"
