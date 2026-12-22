#!/usr/bin/env python3
"""Check accepted ADR applies_to / enforced_by targets and unreviewed boundary edits."""

from __future__ import annotations

import fnmatch
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

ADR_DIRS = ("docs/architecture", "docs/decisions")
REVIEW_BRANCHES = frozenset({"master", "main"})
REVIEW_CANDIDATES = ("origin/HEAD", "origin/master", "origin/main", "master", "main")


@dataclass(frozen=True)
class Finding:
    kind: str
    adr: str
    detail: str


@dataclass(frozen=True)
class AdrRecord:
    path: str
    status: str
    applies_to: tuple[str, ...]
    enforced_by: tuple[str, ...]


@dataclass(frozen=True)
class AdrOptions:
    root: Path
    base: str | None


def parse_frontmatter(text: str) -> dict[str, str | list[str]]:
    text = text.removeprefix("\ufeff")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end < 0:
        if text.endswith("\n---"):
            end = len(text) - 4
        else:
            return {}
    block = text[4:end]
    data: dict[str, str | list[str]] = {}
    current: str | None = None
    for raw in block.splitlines():
        stripped = raw.lstrip()
        if stripped.startswith("- ") and current is not None:
            existing = data.get(current)
            items = list(existing) if isinstance(existing, list) else []
            items.append(stripped[2:].strip().strip("'\""))
            data[current] = items
            continue
        if ":" not in raw or raw.startswith(" "):
            continue
        key, value = raw.split(":", 1)
        key = key.strip()
        value = value.strip()
        current = key
        if value:
            data[key] = value.strip("'\"")
        else:
            data[key] = []
    return data


def as_list(value: str | list[str] | None) -> tuple[str, ...]:
    if value is None:
        return ()
    if isinstance(value, list):
        return tuple(item for item in value if item)
    stripped = value.strip()
    if stripped.startswith("[") and stripped.endswith("]"):
        inner = stripped[1:-1].strip()
        if not inner:
            return ()
        return tuple(
            part.strip().strip("'\"") for part in inner.split(",") if part.strip()
        )
    return (stripped,) if stripped else ()


def load_adrs(root: Path) -> list[AdrRecord]:
    records: list[AdrRecord] = []
    for folder in ADR_DIRS:
        directory = root / folder
        if not directory.is_dir():
            continue
        for path in sorted(directory.rglob("*.md")):
            try:
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError) as err:
                relative = path.resolve().relative_to(root.resolve()).as_posix()
                raise RuntimeError(f"unreadable adr: {relative}") from err
            meta = parse_frontmatter(text)
            status = str(meta.get("status", "")).lower()
            applies = as_list(meta.get("applies_to") if "applies_to" in meta else None)
            enforced = as_list(
                meta.get("enforced_by") if "enforced_by" in meta else None
            )
            if not applies and not enforced:
                continue
            records.append(
                AdrRecord(
                    path=path.resolve().relative_to(root.resolve()).as_posix(),
                    status=status,
                    applies_to=applies,
                    enforced_by=enforced,
                )
            )
    return records


def glob_matches(root: Path, pattern: str) -> list[Path]:
    if any(char in pattern for char in "*?[]"):
        return sorted(path for path in root.glob(pattern) if path.exists())
    target = root / pattern
    return [target] if target.exists() else []


def segment_matches(value: str, pattern: str) -> bool:
    return fnmatch.fnmatchcase(value, pattern)


def match_parts(relative: Sequence[str], pattern: Sequence[str]) -> bool:
    if not pattern:
        return not relative
    head = pattern[0]
    rest = pattern[1:]
    if head == "**":
        if match_parts(relative, rest):
            return True
        return bool(relative) and match_parts(relative[1:], pattern)
    if not relative:
        return False
    return segment_matches(relative[0], head) and match_parts(relative[1:], rest)


def path_matches(relative: str, pattern: str) -> bool:
    rel = relative.replace("\\", "/")
    pat = pattern.replace("\\", "/").rstrip("/")
    if rel == pat:
        return True
    if not any(char in pat for char in "*?[]"):
        return rel.startswith(pat + "/")
    return match_parts(rel.split("/"), pat.split("/"))


def run_git(root: Path, args: Sequence[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )


def git_text(root: Path, args: Sequence[str]) -> str:
    result = run_git(root, args)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout


def default_review_base(root: Path) -> str:
    branch = git_text(root, ["rev-parse", "--abbrev-ref", "HEAD"]).strip()
    if branch in REVIEW_BRANCHES:
        return "HEAD"
    for candidate in REVIEW_CANDIDATES:
        probe = run_git(root, ["rev-parse", "--verify", "--quiet", candidate])
        if probe.returncode != 0:
            continue
        merge = run_git(root, ["merge-base", "HEAD", candidate])
        if merge.returncode == 0 and merge.stdout.strip():
            return merge.stdout.strip()
    return "HEAD"


def git_changed_files(root: Path, base: str) -> set[str] | None:
    git_dir = root / ".git"
    if not git_dir.exists():
        return None
    commands = (
        ["diff", "--name-only", base],
        ["diff", "--name-only", "--cached", base],
        ["ls-files", "--others", "--exclude-standard"],
    )
    changed: set[str] = set()
    for command in commands:
        for line in git_text(root, command).splitlines():
            if line:
                changed.add(line.replace("\\", "/"))
    return changed


def check_traceability(root: Path, *, base: str | None = None) -> list[Finding]:
    root = root.resolve()
    findings: list[Finding] = []
    chosen = base
    if chosen is None and (root / ".git").exists():
        chosen = default_review_base(root)
    changed = None if chosen is None else git_changed_files(root, chosen)
    for adr in load_adrs(root):
        if adr.status != "accepted":
            continue
        findings.extend(
            Finding("missing-applies-to", adr.path, pattern)
            for pattern in adr.applies_to
            if not glob_matches(root, pattern)
        )
        findings.extend(
            Finding("missing-enforced-by", adr.path, pattern)
            for pattern in adr.enforced_by
            if not glob_matches(root, pattern)
        )
        if changed is None or adr.path in changed:
            continue
        findings.extend(
            Finding("unreviewed-edit", adr.path, path)
            for path in sorted(changed)
            if any(path_matches(path, pattern) for pattern in adr.applies_to)
        )
    findings.sort(key=lambda item: (item.kind, item.adr, item.detail))
    return findings


def parse_options(argv: Sequence[str] | None = None) -> AdrOptions:
    tokens = list(sys.argv[1:] if argv is None else argv)
    root = Path.cwd()
    base: str | None = None
    cursor = 0
    while cursor < len(tokens):
        item = tokens[cursor]
        if item in {"-h", "--help"}:
            print("usage: check_adr_traceability.py [--root PATH] [--base REV]")
            raise SystemExit(0)
        if item not in {"--root", "--base"}:
            raise ValueError(f"unknown argument: {item}")
        if cursor + 1 >= len(tokens):
            raise ValueError(f"missing value for {item}")
        value = tokens[cursor + 1]
        if item == "--root":
            root = Path(value)
        else:
            base = value
        cursor += 2
    return AdrOptions(root=root, base=base)


def main(argv: Sequence[str] | None = None) -> int:
    try:
        options = parse_options(argv)
    except ValueError as err:
        print(f"check_adr_traceability.py: {err}", file=sys.stderr)
        return 2
    root = options.root
    if not root.is_dir():
        print(
            f"check_adr_traceability.py: root is not a directory: {root}",
            file=sys.stderr,
        )
        return 2
    try:
        findings = check_traceability(root, base=options.base)
    except (OSError, RuntimeError, ValueError) as err:
        print(f"check_adr_traceability.py: {err}", file=sys.stderr)
        return 2
    for item in findings:
        print(f"{item.kind}: {item.adr}: {item.detail}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
