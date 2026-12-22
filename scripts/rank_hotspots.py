#!/usr/bin/env python3
"""Rank git-churn x size/complexity hotspots and check Sprawl charter overlaps."""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tomllib
from collections import Counter
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

MetricKind = Literal["complexity", "size", "combined"]
OverlapKind = Literal["file-paths", "file-tests", "glob-paths", "glob-tests"]

BRANCH_PATTERN = re.compile(
    r"\b(?:if|elif|for|while|case|catch|except|switch)\b|&&|\|\|"
)
CHAR_CLASS_PATTERN = re.compile(r"\[([^\]]+)\]")
AST_BRANCH_TYPES = (
    ast.If,
    ast.IfExp,
    ast.For,
    ast.AsyncFor,
    ast.While,
    ast.ExceptHandler,
    ast.Assert,
)


class HotspotError(Exception):
    """Raised when CLI configuration, TOML parsing, or git inspection fails."""


@dataclass(frozen=True)
class ModuleCharter:
    """Module path and test globs loaded from agent-practice-sprawl.toml."""

    name: str
    paths: tuple[str, ...]
    tests: tuple[str, ...]


@dataclass(frozen=True)
class SprawlConfig:
    """Subset of agent-practice-sprawl.toml needed for ranking and overlap checks."""

    path: str
    source: tuple[str, ...]
    tests: tuple[str, ...]
    generated: tuple[str, ...]
    vendor: tuple[str, ...]
    modules: tuple[ModuleCharter, ...]


@dataclass(frozen=True)
class HotspotRow:
    """Measured hotspot entry for one tracked file."""

    path: str
    module: str
    churn: int
    lines: int
    complexity: int
    score: int


@dataclass(frozen=True)
class CharterOverlap:
    """One overlapping module glob or multi-claimed tracked file."""

    kind: OverlapKind
    subject: str
    modules: tuple[str, ...]
    patterns: tuple[str, ...]


@dataclass(frozen=True)
class AnalysisReport:
    """Combined hotspot ranking and charter overlap verification output."""

    repo: str
    since: str
    metric: MetricKind
    sprawl_config: str | None
    hotspots: tuple[HotspotRow, ...]
    overlaps: tuple[CharterOverlap, ...]


def clean_posix(raw_text: str) -> str:
    """Convert path separators to POSIX form and strip leading './'."""
    text = raw_text.replace("\\", "/")
    while text.startswith("./"):
        text = text[2:]
    return text


def clean_glob(raw_glob: str) -> str:
    """Normalize a glob from config for PurePosixPath.full_match."""
    cleaned = clean_posix(raw_glob)
    return f"{cleaned}**" if cleaned.endswith("/") else cleaned


def matches_patterns(rel_path: str, patterns: Sequence[str]) -> bool:
    """Return True when rel_path matches any glob in patterns."""
    posix_path = PurePosixPath(rel_path)
    return any(posix_path.full_match(pattern) for pattern in patterns)


def first_matching_pattern(rel_path: str, patterns: Sequence[str]) -> str | None:
    """Return the first glob in patterns matching rel_path, or None."""
    posix_path = PurePosixPath(rel_path)
    for pattern in patterns:
        if posix_path.full_match(pattern):
            return pattern
    return None


def git_bytes(repo_root: Path, git_args: Sequence[str]) -> bytes:
    """Execute git in repo_root and return stdout bytes."""
    proc = subprocess.run(
        ["git", "-C", str(repo_root), *git_args],
        check=False,
        capture_output=True,
    )
    if proc.returncode != 0:
        stderr_text = proc.stderr.decode("utf-8", errors="replace").strip()
        raise HotspotError(stderr_text or f"git {' '.join(git_args)} failed")
    return proc.stdout


def locate_repo_root(repo: Path) -> Path:
    """Resolve the git top-level directory for repo."""
    if not repo.exists():
        raise HotspotError(f"repository path does not exist: {repo}")
    top = (
        git_bytes(repo, ["rev-parse", "--show-toplevel"])
        .decode("utf-8", errors="replace")
        .strip()
    )
    return Path(top).resolve()


def list_tracked_files(repo_root: Path) -> list[str]:
    """Return all git-tracked files as sorted POSIX-relative paths."""
    raw = git_bytes(repo_root, ["ls-files", "-z"])
    files = [
        clean_posix(entry.decode("utf-8", errors="surrogateescape"))
        for entry in raw.split(b"\x00")
        if entry
    ]
    return sorted(files)


def scan_git_churn(repo_root: Path, since: str) -> dict[str, int]:
    """Count per-file commit touches in one git log pass with rename roll-up."""
    head_check = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--verify", "--quiet", "HEAD"],
        check=False,
        capture_output=True,
    )
    if head_check.returncode != 0:
        return {}
    log_args = ["log", "-M", "--name-status", "--format=", "-z"]
    if since and since.lower() != "all":
        log_args.insert(1, f"--since={since}")
    raw = git_bytes(repo_root, log_args)
    return tally_churn_tokens(raw)


def tally_churn_tokens(raw: bytes) -> dict[str, int]:
    """Parse NUL-delimited git log --name-status tokens into per-file counts."""
    tokens = [
        tok.decode("utf-8", errors="surrogateescape") for tok in raw.split(b"\x00")
    ]
    counts: Counter[str] = Counter()
    alias_map: dict[str, str] = {}
    idx = 0
    total = len(tokens)
    while idx < total:
        status = tokens[idx].lstrip("\n")
        idx += 1
        if not status:
            continue
        code = status[0]
        if code in {"R", "C"} and idx + 1 < total:
            old_path = clean_posix(tokens[idx])
            new_path = clean_posix(tokens[idx + 1])
            idx += 2
            current = alias_map.get(new_path, new_path)
            counts[current] += 1
            if code == "R":
                alias_map[old_path] = current
        elif idx < total:
            touched = clean_posix(tokens[idx])
            idx += 1
            current = alias_map.get(touched, touched)
            counts[current] += 1
    return dict(counts)


def read_string_tuple(mapping: Mapping[str, object], key: str) -> tuple[str, ...]:
    """Read a list-of-strings field from a TOML table as normalized globs."""
    raw = mapping.get(key, [])
    if not isinstance(raw, list):
        return ()
    return tuple(clean_glob(str(entry)) for entry in raw)


def load_sprawl_config(config_path: Path) -> SprawlConfig:
    """Parse growth globs and module charters from agent-practice-sprawl.toml."""
    if not config_path.is_file():
        raise HotspotError(f"sprawl config not found: {config_path}")
    try:
        parsed = tomllib.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as err:
        raise HotspotError(f"cannot parse sprawl config {config_path}: {err}") from err

    growth_raw = parsed.get("growth", {})
    growth: Mapping[str, object] = growth_raw if isinstance(growth_raw, dict) else {}
    modules: list[ModuleCharter] = []
    raw_modules = parsed.get("module", [])
    if isinstance(raw_modules, list):
        for entry in raw_modules:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            if not isinstance(name, str) or not name:
                continue
            modules.append(
                ModuleCharter(
                    name=name,
                    paths=read_string_tuple(entry, "paths"),
                    tests=read_string_tuple(entry, "tests"),
                )
            )
    return SprawlConfig(
        path=str(config_path),
        source=read_string_tuple(growth, "source"),
        tests=read_string_tuple(growth, "tests"),
        generated=read_string_tuple(growth, "generated"),
        vendor=read_string_tuple(growth, "vendor"),
        modules=tuple(modules),
    )


def load_measure_complexity(measure_path: Path) -> dict[str, int]:
    """Sum per-file cyclomatic scores from `agent-practice-sprawl measure --json`."""
    if not measure_path.is_file():
        raise HotspotError(f"measure JSON not found: {measure_path}")
    try:
        parsed: object = json.loads(measure_path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise HotspotError(f"cannot read measure JSON {measure_path}: {err}") from err
    if not isinstance(parsed, dict):
        raise HotspotError(f"measure JSON root must be an object: {measure_path}")
    counts = parsed.get("counts", {})
    functions = counts.get("functions", {}) if isinstance(counts, dict) else {}
    if not isinstance(functions, dict):
        return {}
    totals: Counter[str] = Counter()
    for func_id, score in functions.items():
        if isinstance(func_id, str) and isinstance(score, int | float):
            file_part = clean_posix(func_id.split("::", 1)[0])
            totals[file_part] += int(score)
    return dict(totals)


def python_ast_complexity(source_text: str) -> int | None:
    """Compute file-level McCabe cyclomatic complexity using stdlib ast."""
    try:
        tree = ast.parse(source_text)
    except SyntaxError:
        return None
    score = 1
    for node in ast.walk(tree):
        if isinstance(node, AST_BRANCH_TYPES):
            score += 1
        elif isinstance(node, ast.BoolOp):
            score += max(len(node.values) - 1, 0)
        elif isinstance(node, ast.comprehension):
            score += 1 + len(node.ifs)
        elif isinstance(node, ast.match_case):
            is_wildcard = (
                isinstance(node.pattern, ast.MatchAs)
                and node.pattern.pattern is None
                and node.guard is None
            )
            if not is_wildcard:
                score += 1
    return score


def measure_file(file_path: Path, rel_path: str) -> tuple[int, int] | None:
    """Measure (lines, complexity) in one read; return None for binary files."""
    if not file_path.is_file():
        return None
    raw_bytes = file_path.read_bytes()
    if b"\x00" in raw_bytes:
        return None
    source_text = raw_bytes.decode("utf-8", errors="replace")
    line_count = len(source_text.splitlines())
    if line_count == 0:
        return 0, 1
    if rel_path.endswith(".py"):
        ast_score = python_ast_complexity(source_text)
        if ast_score is not None:
            return line_count, ast_score
    branch_hits = len(BRANCH_PATTERN.findall(source_text))
    return line_count, 1 + branch_hits


def compute_score(churn: int, lines: int, complexity: int, metric: MetricKind) -> int:
    """Compute the hotspot score for the chosen ranking metric."""
    if metric == "size":
        return churn * lines
    if metric == "combined":
        return churn * (lines + complexity * 10)
    return churn * complexity


def resolve_module_owner(rel_path: str, config: SprawlConfig | None) -> str:
    """Return the first matching module charter name, or 'unassigned' / ''."""
    if config is None:
        return ""
    for charter in config.modules:
        if matches_patterns(rel_path, charter.paths) or matches_patterns(
            rel_path, charter.tests
        ):
            return charter.name
    return "unassigned"


def is_rank_candidate(
    rel_path: str,
    config: SprawlConfig | None,
    *,
    include_tests: bool,
) -> bool:
    """Decide whether a tracked file should enter the hotspot ranking."""
    if config is None:
        return True
    if matches_patterns(rel_path, config.generated) or matches_patterns(
        rel_path, config.vendor
    ):
        return False
    is_test_file = matches_patterns(rel_path, config.tests)
    if is_test_file and not include_tests:
        return False
    if config.source:
        return matches_patterns(rel_path, config.source) or (
            include_tests and is_test_file
        )
    return True


@dataclass(frozen=True)
class RankOptions:
    """Parameters controlling hotspot selection and scoring."""

    config: SprawlConfig | None = None
    measure_map: Mapping[str, int] | None = None
    metric: MetricKind = "complexity"
    include_tests: bool = False
    module_filter: str | None = None


def rank_files(
    repo_root: Path,
    tracked_files: Sequence[str],
    churn_map: Mapping[str, int],
    options: RankOptions,
) -> list[HotspotRow]:
    """Measure and sort candidate files by hotspot score descending."""
    config = options.config
    measure_map = options.measure_map or {}
    if options.module_filter is not None and config is not None:
        known = {charter.name for charter in config.modules}
        if options.module_filter not in known:
            raise HotspotError(
                f"module {options.module_filter!r} not found in {config.path}"
            )

    rows: list[HotspotRow] = []
    for rel_path in tracked_files:
        if not is_rank_candidate(rel_path, config, include_tests=options.include_tests):
            continue
        owner = resolve_module_owner(rel_path, config)
        if options.module_filter is not None and owner != options.module_filter:
            continue
        measured = measure_file(repo_root / rel_path, rel_path)
        if measured is None:
            continue
        line_count, builtin_complexity = measured
        complexity = measure_map.get(rel_path, 0) or builtin_complexity
        churn = churn_map.get(rel_path, 0)
        score = compute_score(churn, line_count, complexity, options.metric)
        rows.append(
            HotspotRow(
                path=rel_path,
                module=owner,
                churn=churn,
                lines=line_count,
                complexity=complexity,
                score=score,
            )
        )

    rows.sort(
        key=lambda row: (
            -row.score,
            -(row.churn * row.lines),
            -row.complexity,
            -row.lines,
            row.path,
        )
    )
    return rows


def substitute_char_class(match: re.Match[str]) -> str:
    """Pick one concrete character that satisfies a glob [...] bracket expression."""
    body = match.group(1)
    if body.startswith(("!", "^")):
        excluded = set(body[1:])
        for candidate in "abcdefghijklmnopqrstuvwxyz0123456789_":
            if candidate not in excluded:
                return candidate
        return "z"
    return body[0]


def synthesize_witness(glob_pattern: str) -> str:
    """Construct a concrete POSIX path witness for a glob pattern."""
    witness = CHAR_CLASS_PATTERN.sub(substitute_char_class, glob_pattern)
    witness = witness.replace("**", "__dir__/__sub__")
    witness = witness.replace("*", "__name__")
    witness = witness.replace("?", "x")
    return clean_posix(witness).strip("/")


def collect_file_overlaps(
    rel_path: str,
    modules: Sequence[ModuleCharter],
) -> list[CharterOverlap]:
    """Check one tracked file for overlapping module path or test claims."""
    path_hits: list[tuple[str, str]] = []
    test_hits: list[tuple[str, str]] = []
    for charter in modules:
        matched_path = first_matching_pattern(rel_path, charter.paths)
        if matched_path is not None:
            path_hits.append((charter.name, matched_path))
        matched_test = first_matching_pattern(rel_path, charter.tests)
        if matched_test is not None:
            test_hits.append((charter.name, matched_test))
    found: list[CharterOverlap] = []
    if len(path_hits) > 1:
        found.append(
            CharterOverlap(
                kind="file-paths",
                subject=rel_path,
                modules=tuple(name for name, _ in path_hits),
                patterns=tuple(pat for _, pat in path_hits),
            )
        )
    if len(test_hits) > 1:
        found.append(
            CharterOverlap(
                kind="file-tests",
                subject=rel_path,
                modules=tuple(name for name, _ in test_hits),
                patterns=tuple(pat for _, pat in test_hits),
            )
        )
    return found


def find_file_overlaps(
    tracked_files: Sequence[str],
    config: SprawlConfig,
) -> list[CharterOverlap]:
    """Flag tracked files matched by more than one module's paths or tests globs."""
    overlaps: list[CharterOverlap] = []
    for rel_path in tracked_files:
        if matches_patterns(rel_path, config.generated) or matches_patterns(
            rel_path, config.vendor
        ):
            continue
        overlaps.extend(collect_file_overlaps(rel_path, config.modules))
    return overlaps


def patterns_overlap_witness(pat_a: str, pat_b: str) -> str | None:
    """Return a proven shared witness path when pat_a and pat_b overlap, else None."""
    if pat_a == pat_b:
        return pat_a
    for candidate_pat, other_pat in ((pat_a, pat_b), (pat_b, pat_a)):
        witness = synthesize_witness(candidate_pat)
        if not witness:
            continue
        probe = PurePosixPath(witness)
        if probe.full_match(candidate_pat) and probe.full_match(other_pat):
            return witness
    return None


def compare_glob_sets(
    kind: OverlapKind,
    module_pair: tuple[str, str],
    globs_left: Sequence[str],
    globs_right: Sequence[str],
) -> list[CharterOverlap]:
    """Compare two modules' glob lists and collect proven overlaps."""
    overlaps: list[CharterOverlap] = []
    for pat_left in globs_left:
        for pat_right in globs_right:
            witness = patterns_overlap_witness(pat_left, pat_right)
            if witness is not None:
                overlaps.append(
                    CharterOverlap(
                        kind=kind,
                        subject=witness,
                        modules=module_pair,
                        patterns=(pat_left, pat_right),
                    )
                )
    return overlaps


def find_glob_overlaps(config: SprawlConfig) -> list[CharterOverlap]:
    """Flag pairs of module globs that provably overlap even without committed files."""
    overlaps: list[CharterOverlap] = []
    modules = config.modules
    for first_idx, mod_left in enumerate(modules):
        for mod_right in modules[first_idx + 1 :]:
            pair = (mod_left.name, mod_right.name)
            overlaps.extend(
                compare_glob_sets("glob-paths", pair, mod_left.paths, mod_right.paths)
            )
            overlaps.extend(
                compare_glob_sets("glob-tests", pair, mod_left.tests, mod_right.tests)
            )
    return overlaps


def verify_charter_overlaps(
    tracked_files: Sequence[str],
    config: SprawlConfig,
) -> tuple[CharterOverlap, ...]:
    """Combine file-level and static glob-level charter overlaps deterministically."""
    file_overlaps = find_file_overlaps(tracked_files, config)
    covered_pairs: set[tuple[str, frozenset[str], frozenset[str]]] = set()
    for overlap in file_overlaps:
        family = "paths" if overlap.kind == "file-paths" else "tests"
        for idx, mod_a in enumerate(overlap.modules):
            for jdx in range(idx + 1, len(overlap.modules)):
                covered_pairs.add(
                    (
                        family,
                        frozenset((mod_a, overlap.modules[jdx])),
                        frozenset((overlap.patterns[idx], overlap.patterns[jdx])),
                    )
                )

    glob_overlaps = [
        overlap
        for overlap in find_glob_overlaps(config)
        if (
            "paths" if overlap.kind == "glob-paths" else "tests",
            frozenset(overlap.modules),
            frozenset(overlap.patterns),
        )
        not in covered_pairs
    ]
    unique = sorted(
        set(file_overlaps + glob_overlaps),
        key=lambda entry: (entry.kind, entry.subject, entry.modules, entry.patterns),
    )
    return tuple(unique)


def format_text(report: AnalysisReport, *, overlaps_only: bool) -> str:
    """Render hotspot rankings and charter overlap findings as plain text."""
    lines: list[str] = []
    if not overlaps_only:
        header = (
            f"Hotspots (since={report.since}, metric={report.metric}, "
            f"shown={len(report.hotspots)}):"
        )
        lines.append(header)
        if not report.hotspots:
            lines.append("  (no matching tracked files)")
        else:
            lines.append("  SCORE   CHURN  COMPLEXITY  LINES  MODULE  PATH")
            for row in report.hotspots:
                module_col = row.module or "-"
                lines.append(
                    f"  {row.score:>5}  {row.churn:>6}  {row.complexity:>10}  "
                    f"{row.lines:>5}  {module_col}  {row.path}"
                )
    if report.sprawl_config is not None:
        if lines:
            lines.append("")
        verdict = "PASS" if not report.overlaps else "FAIL"
        summary = (
            f"Charter overlaps ({verdict}): {len(report.overlaps)} finding(s) "
            f"in {report.sprawl_config}"
        )
        lines.append(summary)
        for overlap in report.overlaps:
            mod_list = ", ".join(overlap.modules)
            pat_list = ", ".join(overlap.patterns)
            detail = f"  [{overlap.kind}] {overlap.subject} -> modules [{mod_list}]"
            lines.append(f"{detail} (patterns: {pat_list})")
    return "\n".join(lines)


def format_json(report: AnalysisReport) -> str:
    """Render deterministic JSON output for scripts and agents."""
    payload = {
        "ok": not report.overlaps,
        "repo": report.repo,
        "since": report.since,
        "metric": report.metric,
        "sprawl_config": report.sprawl_config,
        "hotspots": [
            {
                "path": row.path,
                "module": row.module,
                "churn": row.churn,
                "lines": row.lines,
                "complexity": row.complexity,
                "score": row.score,
            }
            for row in report.hotspots
        ],
        "overlaps": [
            {
                "kind": overlap.kind,
                "subject": overlap.subject,
                "modules": list(overlap.modules),
                "patterns": list(overlap.patterns),
            }
            for overlap in report.overlaps
        ],
    }
    return json.dumps(payload, indent=2)


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI argument parser."""
    parser = argparse.ArgumentParser(
        description=(
            "Rank git-churn x size/complexity hotspots and verify charter overlaps."
        ),
    )
    parser.add_argument(
        "--repo", default=".", help="Git repository path (default: current directory)."
    )
    parser.add_argument(
        "--since",
        default="6.months",
        help="Git log window for churn, or 'all' for full history (default: 6.months).",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=20,
        help="Maximum number of hotspot rows to print; 0 prints all (default: 20).",
    )
    parser.add_argument(
        "--metric",
        choices=("complexity", "size", "combined"),
        default="complexity",
        help="Score metric: complexity, size, or combined (default: complexity).",
    )
    parser.add_argument(
        "--module",
        default=None,
        help="Filter hotspots to one named module in agent-practice-sprawl.toml.",
    )
    parser.add_argument(
        "--sprawl-config",
        default=None,
        metavar="PATH",
        help="Path to agent-practice-sprawl.toml (auto-detected at repo root).",
    )
    parser.add_argument(
        "--no-sprawl",
        action="store_true",
        help="Ignore agent-practice-sprawl.toml and run pure git hotspot ranking.",
    )
    parser.add_argument(
        "--measure-json",
        default=None,
        metavar="PATH",
        help="Optional JSON file from `agent-practice-sprawl measure --json`.",
    )
    parser.add_argument(
        "--include-tests",
        action="store_true",
        help="Include test files in the hotspot ranking.",
    )
    parser.add_argument(
        "--overlaps-only",
        action="store_true",
        help="Skip hotspot ranking and only verify charter overlaps.",
    )
    parser.add_argument(
        "--allow-overlaps",
        action="store_true",
        help="Report charter overlaps without exiting 1.",
    )
    parser.add_argument(
        "--format",
        choices=("text", "json"),
        default="text",
        help="Output format (default: text).",
    )
    return parser


def resolve_sprawl_config(
    repo_root: Path,
    explicit_path: str | None,
    *,
    no_sprawl: bool,
    require_config: bool,
) -> SprawlConfig | None:
    """Resolve and load agent-practice-sprawl.toml if present or required."""
    if no_sprawl:
        if require_config:
            raise HotspotError("--overlaps-only cannot be combined with --no-sprawl")
        return None
    if explicit_path is not None:
        return load_sprawl_config(Path(explicit_path))
    default_path = repo_root / "agent-practice-sprawl.toml"
    if default_path.is_file():
        return load_sprawl_config(default_path)
    if require_config:
        raise HotspotError(f"sprawl config not found: {default_path}")
    return None


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint returning 0 on clean pass, 1 on charter overlaps, 2 on error."""
    args = build_parser().parse_args(argv)
    try:
        if args.top < 0:
            raise HotspotError("--top must be >= 0")
        repo_root = locate_repo_root(Path(args.repo))
        config = resolve_sprawl_config(
            repo_root,
            args.sprawl_config,
            no_sprawl=args.no_sprawl,
            require_config=args.overlaps_only or args.module is not None,
        )
        tracked_files = list_tracked_files(repo_root)
        overlaps = (
            verify_charter_overlaps(tracked_files, config) if config is not None else ()
        )
        hotspots: list[HotspotRow] = []
        if not args.overlaps_only:
            churn_map = scan_git_churn(repo_root, args.since)
            measure_map = (
                load_measure_complexity(Path(args.measure_json))
                if args.measure_json is not None
                else {}
            )
            ranked = rank_files(
                repo_root,
                tracked_files,
                churn_map,
                RankOptions(
                    config=config,
                    measure_map=measure_map,
                    metric=args.metric,
                    include_tests=args.include_tests,
                    module_filter=args.module,
                ),
            )
            hotspots = ranked if args.top == 0 else ranked[: args.top]
        report = AnalysisReport(
            repo=str(repo_root),
            since=args.since,
            metric=args.metric,
            sprawl_config=config.path if config is not None else None,
            hotspots=tuple(hotspots),
            overlaps=overlaps,
        )
    except HotspotError as err:
        print(f"rank_hotspots.py: {err}", file=sys.stderr)
        return 2

    output = (
        format_json(report)
        if args.format == "json"
        else format_text(report, overlaps_only=args.overlaps_only)
    )
    print(output)
    if report.overlaps and not args.allow_overlaps:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
