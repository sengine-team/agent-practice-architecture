"""Read host CLI JSON for scripts/install-main.bash."""

from __future__ import annotations

import json
import sys


def claude_path(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise TypeError("claude marketplace list is not an array")
    for item in data:
        if isinstance(item, dict) and item.get("name") == name:
            path = item.get("path") or item.get("installLocation") or ""
            return str(path)
    return ""


def claude_has(data: object, plugin_id: str) -> str:
    if not isinstance(data, list):
        raise TypeError("claude plugin list is not an array")
    for item in data:
        if (
            isinstance(item, dict)
            and item.get("id") == plugin_id
            and item.get("scope", "user") == "user"
        ):
            return "yes"
    return "no"


def codex_root(data: object, name: str) -> str:
    rows = data.get("marketplaces") if isinstance(data, dict) else None
    if not isinstance(rows, list):
        raise TypeError("codex marketplace list has no marketplaces array")
    for item in rows:
        if item.get("name") == name:
            return item["root"]
    return ""


def codex_has(data: object, plugin: str, marketplace: str) -> str:
    installed = data.get("installed") if isinstance(data, dict) else None
    if not isinstance(installed, list):
        raise TypeError("codex plugin list has no installed array")
    for item in installed:
        if not isinstance(item, dict):
            continue
        if item.get("name") == plugin and item.get("marketplaceName") == marketplace:
            return "yes"
    return "no"


def grok_count(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise TypeError("grok plugin list is not an array")
    matches = [row for row in data if row["name"] == name]
    keys = {row["repo_key"] for row in matches}
    if any(row["name"] != name and row["repo_key"] in keys for row in data):
        raise ValueError("another Grok plugin shares this plugin's repository")
    return str(len(matches))


def agy_has(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise TypeError("agy plugin list is not an array")
    for item in data:
        if isinstance(item, dict) and item.get("name") == name:
            return "yes"
    return "no"


def answer(mode: str, data: object, args: list[str]) -> str:
    if mode == "claude-path":
        return claude_path(data, args[0])
    if mode == "claude-has":
        return claude_has(data, args[0])
    if mode == "codex-root":
        return codex_root(data, args[0])
    if mode == "codex-has":
        return codex_has(data, args[0], args[1])
    if mode == "grok-count":
        return grok_count(data, args[0])
    if mode == "agy-has":
        return agy_has(data, args[0])
    raise ValueError(f"unknown query {mode}")


def main() -> None:
    mode = sys.argv[1]
    try:
        data: object = json.load(sys.stdin)
        text = answer(mode, data, sys.argv[2:])
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as err:
        print(f"install_query.py: {err}", file=sys.stderr)
        sys.exit(1)
    if text:
        print(text)


if __name__ == "__main__":
    main()
