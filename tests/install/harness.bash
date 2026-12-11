# shellcheck shell=bash
root=$(CDPATH='' cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)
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
	found=$(if [ "$name" = bash ] && cand=$(PATH="$origin_path" command -v bash) && ver=$("$cand" --version) && ver=${ver#*version } && maj=${ver%%.*} && min=${ver#*.} && min=${min%%[!0-9]*} && [ "$((maj > 4 || (maj == 4 && min >= 2)))" -eq 1 ]; then printf '%s\n' "$cand"; else PATH="/usr/bin:/bin:$origin_path" command -v "$name"; fi) || fail "missing tool $name"
	ln -sfn "$found" "$tools/$name"
}

new_work() {
	local present=$1
	local name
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
	for name in python3 bash sh dirname find sort cp mv mkdir ln mktemp rm cat grep; do
		tool_link "$name"
	done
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
	local status=0
	run_install "$@" >"$work/out" 2>"$work/err" || status=$?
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

log_count() {
	local cmd=$1
	shift
	log_rows | python3 -c '
import json, sys
cmd, want = sys.argv[1], sys.argv[2:]
count = 0
for line in sys.stdin:
    row = json.loads(line)
    if row["cmd"] == cmd and (not want or row["args"] == want):
        count += 1
print(count)
' "$cmd" "$@"
}

assert_log_count() {
	local want=$1
	shift
	local got
	got=$(log_count "$@")
	[[ $got == "$want" ]] || fail "log $* count $got, want $want"
}

assert_no_cmd() {
	local got
	got=$(log_count "$1")
	[[ $got == 0 ]] || fail "$1 was called $got times"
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

stage_link() {
	printf '%s\n' "$xdg/agent-practices/agent-practice-architecture/current"
}

link_target() {
	PATH="/usr/bin:/bin:$origin_path" readlink -- "$1"
}

marketplace_name=agent-practice-architecture-local
