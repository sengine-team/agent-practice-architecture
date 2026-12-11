#!/usr/bin/env python3
"""Read host CLI JSON for scripts/install-main.bash."""

from __future__ import annotations

import json
import sys
from typing import Any


def claude_path(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise ValueError("claude marketplace list is not an array")
    for item in data:
        if isinstance(item, dict) and item.get("name") == name:
            path = item.get("path") or item.get("installLocation") or ""
            return str(path)
    return ""


def claude_has(data: object, plugin_id: str) -> str:
    if not isinstance(data, list):
        raise ValueError("claude plugin list is not an array")
    for item in data:
        if isinstance(item, dict) and item.get("id") == plugin_id:
            return "yes"
    return "no"


def _walk_roots(node: object, name: str, found: list[str]) -> None:
    if isinstance(node, dict):
        if node.get("name") == name and "root" in node:
            found.append(str(node["root"]))
        for value in node.values():
            _walk_roots(value, name, found)
    elif isinstance(node, list):
        for value in node:
            _walk_roots(value, name, found)


def codex_root(data: object, name: str) -> str:
    found: list[str] = []
    _walk_roots(data, name, found)
    if found:
        return found[0]
    return ""


def codex_has(data: object, plugin: str, marketplace: str) -> str:
    installed = data.get("installed") if isinstance(data, dict) else None
    if not isinstance(installed, list):
        raise ValueError("codex plugin list has no installed array")
    for item in installed:
        if not isinstance(item, dict):
            continue
        if item.get("name") == plugin and item.get("marketplaceName") == marketplace:
            return "yes"
    return "no"


def grok_keys(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise ValueError("grok plugin list is not an array")
    keys: list[str] = []
    for item in data:
        if not isinstance(item, dict) or item.get("name") != name:
            continue
        key = item.get("repo_key") or name
        if not isinstance(key, str) or key == "" or "\n" in key:
            raise ValueError("grok entry has no usable repo_key")
        keys.append(key)
    return "\n".join(keys)


def agy_has(data: object, name: str) -> str:
    if not isinstance(data, list):
        raise ValueError("agy plugin list is not an array")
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
    if mode == "grok-keys":
        return grok_keys(data, args[0])
    if mode == "agy-has":
        return agy_has(data, args[0])
    raise ValueError(f"unknown query {mode}")


def main() -> None:
    mode = sys.argv[1]
    try:
        data: Any = json.load(sys.stdin)
        text = answer(mode, data, sys.argv[2:])
    except (OSError, ValueError, json.JSONDecodeError) as err:
        print(f"install_query.py: {err}", file=sys.stderr)
        sys.exit(1)
    if text:
        print(text)


if __name__ == "__main__":
    main()
