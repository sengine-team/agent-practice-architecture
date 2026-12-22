#!/usr/bin/env python3
"""Verify that a git diff stays inside a declared module boundary."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tomllib
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from collections.abc import Sequence

ChangeSource = Literal["committed", "staged", "unstaged", "untracked"]
ViolationKind = Literal[
    "excluded",
    "shared-contract",
    "generated-drift",
    "out-of-scope",
]

GLOB_META_CHARS = frozenset("*?[")


class BoundaryError(Exception):
    """Raised when CLI configuration or git inspection fails."""


@dataclass(frozen=True)
class ChangedPath:
    """One path touched by the current git diff or working tree."""

    path: str
    status: str
    source: ChangeSource
    related_path: str | None = None


@dataclass(frozen=True)
class BoundaryConfig:
    """Declared boundary patterns and permissions for a bounded edit."""

    allow: tuple[str, ...]
    exclude: tuple[str, ...] = ()
    contracts: tuple[str, ...] = ()
    generated: tuple[str, ...] = ()
    allow_contract_change: bool = False
    allow_generated_change: bool = False


@dataclass(frozen=True)
class Violation:
    """One boundary violation detected in the diff."""

    path: str
    kind: ViolationKind
    reason: str
    sources: tuple[str, ...]


@dataclass(frozen=True)
class BoundaryReport:
    """Deterministic verification outcome for a patch boundary check."""

    repo: str
    base: str | None
    checked_paths: tuple[str, ...]
    in_scope: tuple[str, ...]
    violations: tuple[Violation, ...]

    @property
    def passed(self) -> bool:
        """Return True when no boundary violations were found."""
        return not self.violations


def normalize_rel_path(raw_path: str) -> str:
    """Normalize a repository-relative path to POSIX separators."""
    cleaned = raw_path.replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    return cleaned.rstrip("/")


def normalize_glob(raw_pattern: str, repo_root: Path) -> str:
    """Normalize a path or glob pattern for PurePosixPath.full_match."""
    cleaned = raw_pattern.replace("\\", "/")
    while cleaned.startswith("./"):
        cleaned = cleaned[2:]
    if cleaned.endswith("/"):
        return f"{cleaned}**"
    has_glob = any(ch in GLOB_META_CHARS for ch in cleaned)
    if not has_glob and cleaned and (repo_root / cleaned).is_dir():
        return f"{cleaned}/**"
    return cleaned


def matches_any(rel_path: str, patterns: Sequence[str]) -> bool:
    """Return True if rel_path matches any normalized POSIX glob pattern."""
    candidate = PurePosixPath(rel_path)
    return any(candidate.full_match(pattern) for pattern in patterns)


def run_git(repo_root: Path, git_args: Sequence[str]) -> bytes:
    """Run a git command in repo_root and return raw stdout bytes."""
    completed = subprocess.run(
        ["git", "-C", str(repo_root), *git_args],
        check=False,
        capture_output=True,
    )
    if completed.returncode != 0:
        detail = completed.stderr.decode("utf-8", errors="replace").strip()
        raise BoundaryError(detail or f"git {' '.join(git_args)} failed")
    return completed.stdout


def resolve_repo_root(repo: Path) -> Path:
    """Resolve the git top-level directory containing repo."""
    if not repo.exists():
        raise BoundaryError(f"repository path does not exist: {repo}")
    raw_root = run_git(repo, ["rev-parse", "--show-toplevel"])
    root_text = raw_root.decode("utf-8", errors="replace").strip()
    return Path(root_text).resolve()


def has_head_commit(repo_root: Path) -> bool:
    """Return True when the repository has at least one commit on HEAD."""
    completed = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--verify", "--quiet", "HEAD"],
        check=False,
        capture_output=True,
    )
    return completed.returncode == 0


def parse_name_status_z(payload: bytes, source: ChangeSource) -> list[ChangedPath]:
    """Parse NUL-delimited `git diff --name-status -M -z` output."""
    tokens = [
        tok.decode("utf-8", errors="surrogateescape") for tok in payload.split(b"\x00")
    ]
    changes: list[ChangedPath] = []
    index = 0
    limit = len(tokens)
    while index < limit:
        status_token = tokens[index].lstrip("\n")
        index += 1
        if not status_token:
            continue
        code = status_token[0]
        if code in {"R", "C"}:
            if index + 1 >= limit:
                raise BoundaryError(
                    f"truncated git rename/copy record for status {status_token!r}"
                )
            old_path = normalize_rel_path(tokens[index])
            new_path = normalize_rel_path(tokens[index + 1])
            index += 2
            if code == "R":
                changes.append(ChangedPath(old_path, status_token, source, new_path))
                changes.append(ChangedPath(new_path, status_token, source, old_path))
            else:
                changes.append(ChangedPath(new_path, status_token, source, old_path))
            continue
        if index >= limit:
            raise BoundaryError(
                f"truncated git diff record for status {status_token!r}"
            )
        changed = normalize_rel_path(tokens[index])
        index += 1
        changes.append(ChangedPath(changed, status_token, source))
    return changes


def collect_changed_paths(
    repo_root: Path,
    *,
    base: str | None,
    include_untracked: bool,
) -> list[ChangedPath]:
    """Collect committed (from base), staged, unstaged, and untracked paths."""
    changes: list[ChangedPath] = []
    head_exists = has_head_commit(repo_root)
    if base is not None:
        run_git(repo_root, ["rev-parse", "--verify", "--quiet", f"{base}^{{commit}}"])
        if head_exists:
            committed = run_git(
                repo_root, ["diff", "--name-status", "-M", "-z", base, "HEAD"]
            )
            changes.extend(parse_name_status_z(committed, "committed"))
    staged = run_git(repo_root, ["diff", "--name-status", "-M", "-z", "--cached"])
    changes.extend(parse_name_status_z(staged, "staged"))
    if head_exists:
        unstaged = run_git(repo_root, ["diff", "--name-status", "-M", "-z"])
        changes.extend(parse_name_status_z(unstaged, "unstaged"))
    if include_untracked:
        untracked_raw = run_git(
            repo_root, ["ls-files", "--others", "--exclude-standard", "-z"]
        )
        for entry in untracked_raw.split(b"\x00"):
            if entry:
                rel_path = normalize_rel_path(
                    entry.decode("utf-8", errors="surrogateescape")
                )
                changes.append(ChangedPath(rel_path, "?", "untracked"))
    return changes


def read_string_list(table: dict[str, object], key: str) -> list[str]:
    """Read a list-of-strings field from a TOML dictionary."""
    entries = table.get(key, [])
    return [str(entry) for entry in entries] if isinstance(entries, list) else []


def index_sprawl_modules(parsed: dict[str, object]) -> dict[str, dict[str, object]]:
    """Index [[module]] tables from parsed TOML by module name."""
    modules_raw = parsed.get("module", [])
    if not isinstance(modules_raw, list):
        return {}
    indexed: dict[str, dict[str, object]] = {}
    for entry in modules_raw:
        if isinstance(entry, dict) and isinstance(entry.get("name"), str):
            indexed[entry["name"]] = entry
    return indexed


def load_sprawl_patterns(
    config_path: Path,
    module_names: Sequence[str],
    *,
    include_tests: bool,
) -> tuple[list[str], list[str]]:
    """Load module paths and generated globs from agent-practice-sprawl.toml."""
    if not config_path.is_file():
        raise BoundaryError(f"sprawl config not found: {config_path}")
    try:
        parsed = tomllib.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        raise BoundaryError(f"cannot read sprawl config {config_path}: {err}") from err

    growth_raw = parsed.get("growth", {})
    generated = (
        read_string_list(growth_raw, "generated")
        if isinstance(growth_raw, dict)
        else []
    )
    by_name = index_sprawl_modules(parsed)

    allowed: list[str] = []
    for name in module_names:
        module_entry = by_name.get(name)
        if module_entry is None:
            raise BoundaryError(f"module {name!r} not found in {config_path}")
        allowed.extend(read_string_list(module_entry, "paths"))
        if include_tests:
            allowed.extend(read_string_list(module_entry, "tests"))
    return allowed, generated


def group_sources_by_path(changes: Sequence[ChangedPath]) -> dict[str, tuple[str, ...]]:
    """Collapse change records into unique sorted source labels per path."""
    grouped: dict[str, set[str]] = {}
    for change in changes:
        grouped.setdefault(change.path, set()).add(change.source)
    return {path: tuple(sorted(sources)) for path, sources in sorted(grouped.items())}


def classify_path(
    rel_path: str,
    sources: tuple[str, ...],
    config: BoundaryConfig,
) -> tuple[str | None, Violation | None]:
    """Classify one changed path against boundary patterns."""
    bucket: str | None = None
    violation: Violation | None = None
    if matches_any(rel_path, config.exclude):
        violation = Violation(
            path=rel_path,
            kind="excluded",
            reason="matches an excluded or protected path pattern",
            sources=sources,
        )
    elif matches_any(rel_path, config.contracts):
        bucket = "contract"
        if not config.allow_contract_change:
            violation = Violation(
                path=rel_path,
                kind="shared-contract",
                reason="shared contract changed without --allow-contract-change",
                sources=sources,
            )
    elif matches_any(rel_path, config.generated):
        bucket = "generated"
        if not config.allow_generated_change:
            violation = Violation(
                path=rel_path,
                kind="generated-drift",
                reason="generated file modified without --allow-generated-change",
                sources=sources,
            )
    elif matches_any(rel_path, config.allow):
        bucket = "allowed"
    else:
        violation = Violation(
            path=rel_path,
            kind="out-of-scope",
            reason="path is outside declared allowed module boundary",
            sources=sources,
        )
    return bucket, violation


def find_contract_generated_drift(
    config: BoundaryConfig,
    grouped: dict[str, tuple[str, ...]],
    contract_hits: Sequence[str],
    generated_hits: Sequence[str],
) -> list[Violation]:
    """Detect paired contract/generated drift when only one side changed."""
    if not (config.contracts and config.generated):
        return []
    if contract_hits and not generated_hits:
        reason = "shared contract changed without updating any declared generated file"
        return [
            Violation(
                path=contract_path,
                kind="generated-drift",
                reason=reason,
                sources=grouped[contract_path],
            )
            for contract_path in contract_hits
        ]
    if generated_hits and not contract_hits and config.allow_generated_change:
        reason = "generated file changed without a corresponding shared-contract change"
        return [
            Violation(
                path=gen_path,
                kind="generated-drift",
                reason=reason,
                sources=grouped[gen_path],
            )
            for gen_path in generated_hits
        ]
    return []


def evaluate_boundary(
    changes: Sequence[ChangedPath],
    config: BoundaryConfig,
    repo_root: Path,
    *,
    base: str | None = None,
) -> BoundaryReport:
    """Evaluate collected changes against normalized boundary patterns."""
    normalized = BoundaryConfig(
        allow=tuple(normalize_glob(p, repo_root) for p in config.allow),
        exclude=tuple(normalize_glob(p, repo_root) for p in config.exclude),
        contracts=tuple(normalize_glob(p, repo_root) for p in config.contracts),
        generated=tuple(normalize_glob(p, repo_root) for p in config.generated),
        allow_contract_change=config.allow_contract_change,
        allow_generated_change=config.allow_generated_change,
    )
    grouped = group_sources_by_path(changes)
    in_scope: set[str] = set()
    violations: list[Violation] = []
    contract_hits: list[str] = []
    generated_hits: list[str] = []

    for rel_path, sources in grouped.items():
        bucket, violation = classify_path(rel_path, sources, normalized)
        if bucket == "contract":
            contract_hits.append(rel_path)
        elif bucket == "generated":
            generated_hits.append(rel_path)
        if violation is not None:
            violations.append(violation)
        else:
            in_scope.add(rel_path)

    for drift_violation in find_contract_generated_drift(
        normalized, grouped, contract_hits, generated_hits
    ):
        in_scope.discard(drift_violation.path)
        violations.append(drift_violation)

    ordered_violations = tuple(
        sorted(violations, key=lambda v: (v.path, v.kind, v.reason))
    )
    return BoundaryReport(
        repo=str(repo_root),
        base=base,
        checked_paths=tuple(grouped.keys()),
        in_scope=tuple(sorted(in_scope)),
        violations=ordered_violations,
    )


def format_text(report: BoundaryReport) -> str:
    """Render a deterministic human-readable boundary check summary."""
    status = "PASS" if report.passed else "FAIL"
    lines = [
        f"{status}: checked {len(report.checked_paths)} changed path(s); "
        f"{len(report.in_scope)} in scope, {len(report.violations)} violation(s)."
    ]
    if report.base is not None:
        lines.append(f"Base revision: {report.base}")
    for violation in report.violations:
        source_label = ",".join(violation.sources)
        entry = f"  [{violation.kind}] {violation.path} ({source_label})"
        lines.append(f"{entry}: {violation.reason}")
    return "\n".join(lines)


def format_json(report: BoundaryReport) -> str:
    """Render a deterministic JSON report for scripts and agents."""
    payload = {
        "ok": report.passed,
        "repo": report.repo,
        "base": report.base,
        "checked_paths": list(report.checked_paths),
        "in_scope": list(report.in_scope),
        "violations": [
            {
                "path": violation.path,
                "kind": violation.kind,
                "reason": violation.reason,
                "sources": list(violation.sources),
            }
            for violation in report.violations
        ],
    }
    return json.dumps(payload, indent=2)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description="Verify git diff touches only declared allowed module paths/globs.",
    )
    parser.add_argument(
        "--repo", default=".", help="Git repository path (default: current directory)."
    )
    parser.add_argument(
        "--base",
        default=None,
        help="Starting revision to diff against HEAD plus worktree.",
    )
    parser.add_argument(
        "--allow",
        action="append",
        default=[],
        metavar="GLOB",
        help="Allowed file path, directory, or glob pattern (repeatable).",
    )
    parser.add_argument(
        "--module",
        action="append",
        default=[],
        metavar="NAME",
        help="Load allowed paths from a [[module]] in agent-practice-sprawl.toml.",
    )
    parser.add_argument(
        "--sprawl-config",
        default=None,
        metavar="PATH",
        help="Path to agent-practice-sprawl.toml (default: repo root with --module).",
    )
    parser.add_argument(
        "--include-tests",
        action="store_true",
        help="Also allow [[module]] tests globs when --module is used.",
    )
    parser.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="GLOB",
        help="Protected or excluded path/glob (overrides --allow, repeatable).",
    )
    parser.add_argument(
        "--contract",
        action="append",
        default=[],
        metavar="GLOB",
        help="Shared-contract path/glob flagged unless --allow-contract-change.",
    )
    parser.add_argument(
        "--generated",
        action="append",
        default=[],
        metavar="GLOB",
        help="Generated-file path/glob flagged for drift unless paired with contract.",
    )
    parser.add_argument(
        "--allow-contract-change",
        action="store_true",
        help="Permit edits to paths matching --contract.",
    )
    parser.add_argument(
        "--allow-generated-change",
        action="store_true",
        help="Permit edits to paths matching --generated.",
    )
    parser.add_argument(
        "--no-untracked",
        action="store_true",
        help="Skip untracked working-tree files.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning 0 on pass, 1 on violations, 2 on error."""
    args = build_parser().parse_args(argv)
    try:
        repo_root = resolve_repo_root(Path(args.repo))
        allow_patterns = list(args.allow)
        generated_patterns = list(args.generated)
        if args.module or args.sprawl_config is not None:
            config_path = (
                Path(args.sprawl_config)
                if args.sprawl_config is not None
                else repo_root / "agent-practice-sprawl.toml"
            )
            mod_allow, mod_generated = load_sprawl_patterns(
                config_path,
                args.module,
                include_tests=args.include_tests,
            )
            allow_patterns.extend(mod_allow)
            generated_patterns.extend(mod_generated)
        if not allow_patterns:
            raise BoundaryError("declare at least one --allow pattern or --module name")

        changes = collect_changed_paths(
            repo_root,
            base=args.base,
            include_untracked=not args.no_untracked,
        )
        config = BoundaryConfig(
            allow=tuple(allow_patterns),
            exclude=tuple(args.exclude),
            contracts=tuple(args.contract),
            generated=tuple(generated_patterns),
            allow_contract_change=args.allow_contract_change,
            allow_generated_change=args.allow_generated_change,
        )
        report = evaluate_boundary(changes, config, repo_root, base=args.base)
    except BoundaryError as err:
        print(f"check_patch_boundary.py: {err}", file=sys.stderr)
        return 2

    output = format_json(report) if args.format == "json" else format_text(report)
    print(output)
    return 0 if report.passed else 1


if __name__ == "__main__":
    sys.exit(main())
