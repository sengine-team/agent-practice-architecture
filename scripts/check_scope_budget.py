#!/usr/bin/env python3
"""Reconcile a plan complexity budget against the current git diff."""

from __future__ import annotations

import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Sequence

SERVICE_NAMES = frozenset({"dockerfile", "docker-compose.yml", "docker-compose.yaml"})
PROTOCOL_SUFFIXES = frozenset({".proto", ".avsc"})
PACKAGE_MARKERS = frozenset(
    {"__init__.py", "package.json", "cargo.toml", "go.mod", "cmakelists.txt"}
)
WRAPPER_MARKERS = ("wrapper", "adapter", "facade")
INTEGRATION_BRANCHES = frozenset({"master", "main"})


@dataclass(frozen=True)
class Budget:
    new_modules: int | None
    new_services: int | None
    new_protocols: int | None
    new_wrappers: int | None
    new_lines: int | None


@dataclass(frozen=True)
class Finding:
    kind: str
    detail: str


@dataclass(frozen=True)
class DiffMeasure:
    added_files: tuple[str, ...]
    new_lines: int
    new_modules: int
    new_services: int
    new_protocols: int
    new_wrappers: int


def parse_limit(cell: str) -> int | None:
    value = cell.strip().lower()
    if value in {"", "unset", "-", "n/a"}:
        return None
    return int(value)


def parse_budget(plan: Path) -> Budget:
    text = plan.read_text(encoding="utf-8")
    marker = "## Complexity budget"
    start = text.find(marker)
    if start < 0:
        raise ValueError("plan has no Complexity budget section")
    rest = text[start + len(marker) :]
    next_heading = rest.find("\n## ")
    section = rest if next_heading < 0 else rest[:next_heading]
    rows: dict[str, int | None] = {}
    for line in section.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if (
            len(cells) < 2
            or cells[0].lower() in {"item", "---"}
            or set(cells[0]) <= {"-"}
        ):
            continue
        rows[cells[0].lower()] = parse_limit(cells[1])
    if not rows:
        raise ValueError("Complexity budget table is empty")
    return Budget(
        new_modules=limit_for(rows, "new modules"),
        new_services=limit_for(rows, "new external services"),
        new_protocols=limit_for(rows, "new protocols"),
        new_wrappers=limit_for(rows, "new abstraction"),
        new_lines=limit_for(rows, "new lines"),
    )


def limit_for(rows: dict[str, int | None], prefix: str) -> int | None:
    for key, value in rows.items():
        if key.startswith(prefix):
            return value
    return None


def run_git(root: Path, args: Sequence[str]) -> str:
    result = subprocess.run(
        ["git", "-c", "core.quotepath=off", *args],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or "git command failed")
    return result.stdout


def plan_relative(root: Path, plan: Path) -> str | None:
    try:
        return plan.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def branch_compare_base(root: Path) -> str:
    head = run_git(root, ["rev-parse", "--abbrev-ref", "HEAD"]).strip()
    if head in INTEGRATION_BRANCHES:
        return "HEAD"
    found: list[str] = []
    for name in ("origin/HEAD", "origin/master", "origin/main", "master", "main"):
        probe = subprocess.run(
            ["git", "-c", "core.quotepath=off", "rev-parse", "--verify", name],
            cwd=root,
            check=False,
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            found.append(name)
            break
    if not found:
        return "HEAD"
    return run_git(root, ["merge-base", "HEAD", found[0]]).strip() or "HEAD"


def added_and_lines(
    root: Path, base: str, *, skip: str | None = None
) -> tuple[tuple[str, ...], int]:
    names = run_git(root, ["diff", "--name-only", "--diff-filter=A", base])
    untracked = run_git(root, ["ls-files", "--others", "--exclude-standard"])
    added = {
        line.replace("\\", "/")
        for line in names.splitlines()
        if line and line.replace("\\", "/") != skip
    }
    added.update(
        line.replace("\\", "/")
        for line in untracked.splitlines()
        if line and line.replace("\\", "/") != skip
    )
    numstat = run_git(root, ["diff", "--numstat", base])
    new_lines = 0
    for line in numstat.splitlines():
        parts = line.split("\t")
        if len(parts) < 3 or parts[0] == "-":
            continue
        relative = parts[2].replace("\\", "/")
        if relative == skip:
            continue
        new_lines += int(parts[0])
    for relative in untracked.splitlines():
        posix = relative.replace("\\", "/")
        if posix == skip:
            continue
        path = root / relative
        if not path.is_file():
            continue
        try:
            new_lines += len(path.read_text(encoding="utf-8").splitlines())
        except (OSError, UnicodeDecodeError) as err:
            raise RuntimeError(f"unreadable untracked file: {posix}") from err
    return tuple(sorted(added)), new_lines


def count_modules(added: Sequence[str]) -> int:
    modules: set[str] = set()
    for relative in added:
        path = Path(relative)
        if path.name.lower() not in PACKAGE_MARKERS:
            continue
        parent = path.parent.as_posix()
        modules.add("." if parent == "." else parent)
    return len(modules)


def count_services(added: Sequence[str]) -> int:
    total = 0
    for relative in added:
        name = Path(relative).name.lower()
        if name in SERVICE_NAMES or name.endswith(".service"):
            total += 1
    return total


def count_protocols(added: Sequence[str]) -> int:
    total = 0
    for relative in added:
        path = Path(relative)
        name = path.name.lower()
        if path.suffix.lower() in PROTOCOL_SUFFIXES or name.startswith(
            ("openapi.", "openapi-")
        ):
            total += 1
    return total


def count_wrappers(added: Sequence[str]) -> int:
    total = 0
    for relative in added:
        lowered = relative.lower()
        if any(marker in lowered for marker in WRAPPER_MARKERS):
            total += 1
    return total


def measure_diff(
    root: Path, base: str = "HEAD", *, plan: Path | None = None
) -> DiffMeasure:
    skip = None if plan is None else plan_relative(root, plan)
    added, new_lines = added_and_lines(root, base, skip=skip)
    return DiffMeasure(
        added_files=added,
        new_lines=new_lines,
        new_modules=count_modules(added),
        new_services=count_services(added),
        new_protocols=count_protocols(added),
        new_wrappers=count_wrappers(added),
    )


def over(kind: str, actual: int, limit: int | None) -> Finding | None:
    if limit is None or actual <= limit:
        return None
    return Finding(kind, f"{actual} exceeds budget {limit}")


def reconcile(root: Path, plan: Path, *, base: str | None = None) -> list[Finding]:
    budget = parse_budget(plan)
    chosen = branch_compare_base(root) if base is None else base
    measured = measure_diff(root, chosen, plan=plan)
    return [
        item
        for item in (
            over("new-modules", measured.new_modules, budget.new_modules),
            over("new-services", measured.new_services, budget.new_services),
            over("new-protocols", measured.new_protocols, budget.new_protocols),
            over("new-wrappers", measured.new_wrappers, budget.new_wrappers),
            over("new-lines", measured.new_lines, budget.new_lines),
        )
        if item is not None
    ]


@dataclass(frozen=True)
class Options:
    root: Path
    plan: Path
    base: str | None


def parse_args(argv: Sequence[str] | None = None) -> Options:
    args = list(sys.argv[1:] if argv is None else argv)
    root = Path.cwd()
    plan: Path | None = None
    base: str | None = None
    index = 0
    while index < len(args):
        token = args[index]
        if token in {"-h", "--help"}:
            print("usage: check_scope_budget.py --plan PATH [--root PATH] [--base REV]")
            raise SystemExit(0)
        if token in {"--root", "--plan", "--base"}:
            if index + 1 >= len(args):
                raise ValueError(f"missing value for {token}")
            value = args[index + 1]
            if token == "--root":
                root = Path(value)
            elif token == "--plan":
                plan = Path(value)
            else:
                base = value
            index += 2
            continue
        raise ValueError(f"unknown argument: {token}")
    if plan is None:
        raise ValueError("missing required --plan")
    return Options(root=root, plan=plan, base=base)


def main(argv: Sequence[str] | None = None) -> int:
    try:
        options = parse_args(argv)
    except ValueError as err:
        print(f"check_scope_budget.py: {err}", file=sys.stderr)
        return 2
    root = options.root
    plan = options.plan
    if not root.is_dir():
        print(
            f"check_scope_budget.py: root is not a directory: {root}", file=sys.stderr
        )
        return 2
    if not plan.is_file():
        print(f"check_scope_budget.py: plan is not a file: {plan}", file=sys.stderr)
        return 2
    try:
        findings = reconcile(root, plan, base=options.base)
    except (OSError, ValueError, RuntimeError) as err:
        print(f"check_scope_budget.py: {err}", file=sys.stderr)
        return 2
    for item in findings:
        print(f"{item.kind}: {item.detail}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
