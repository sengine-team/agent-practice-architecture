#!/usr/bin/env python3
"""Detect import and include cycles across Python, TypeScript, and C++."""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Mapping, Sequence

SKIP_DIRS = frozenset(
    {
        ".git",
        ".hg",
        ".svn",
        ".venv",
        "venv",
        "node_modules",
        "vendor",
        "dist",
        "build",
        "__pycache__",
        ".tox",
        ".mypy_cache",
    }
)
PY_SUFFIXES = frozenset({".py"})
TS_SUFFIXES = frozenset({".ts", ".tsx", ".js", ".jsx", ".mts", ".cts"})
CPP_SUFFIXES = frozenset({".c", ".cc", ".cpp", ".cxx", ".h", ".hh", ".hpp", ".hxx"})
TS_IMPORT = re.compile(
    r"(?:import|export)\s+(?:type\s+)?(?:[^'\"]+from\s+)?['\"]([^'\"]+)['\"]"
    + r"|require\(\s*['\"]([^'\"]+)['\"]\s*\)"
    + r"|import\(\s*['\"]([^'\"]+)['\"]\s*\)"
)
TS_JS_TO_TS = ((".js", ".ts"), (".jsx", ".tsx"), (".mjs", ".mts"), (".cjs", ".cts"))
CPP_INCLUDE = re.compile(r'^\s*#\s*include\s+"([^"]+)"')
TS_RESOLVE = ("", ".ts", ".tsx", ".js", ".jsx", ".mts", ".cts")
TS_INDEX = ("index.ts", "index.tsx", "index.js", "index.jsx")


class GraphError(Exception):
    """Raised when a source file cannot be read or parsed."""


@dataclass(frozen=True)
class Cycle:
    language: str
    nodes: tuple[str, ...]


def rel_posix(root: Path, path: Path) -> str | None:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return None


def iter_files(root: Path, suffixes: frozenset[str]) -> list[Path]:
    found: list[Path] = []
    root_resolved = root.resolve()
    for path in root.rglob("*"):
        if not path.is_file():
            continue
        relative = rel_posix(root_resolved, path)
        if relative is None:
            continue
        if any(part in SKIP_DIRS for part in Path(relative).parts):
            continue
        if path.suffix in suffixes:
            found.append(path)
    return sorted(found)


def tarjan_cycles(graph: Mapping[str, Sequence[str]]) -> list[tuple[str, ...]]:
    index = 0
    stack: list[str] = []
    on_stack: set[str] = set()
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    cycles: list[tuple[str, ...]] = []

    def strongconnect(node: str) -> None:
        nonlocal index
        indices[node] = index
        lowlink[node] = index
        index += 1
        stack.append(node)
        on_stack.add(node)
        for neighbor in graph.get(node, ()):
            if neighbor not in indices:
                strongconnect(neighbor)
                lowlink[node] = min(lowlink[node], lowlink[neighbor])
            elif neighbor in on_stack:
                lowlink[node] = min(lowlink[node], indices[neighbor])
        if lowlink[node] != indices[node]:
            return
        component: list[str] = []
        while True:
            member = stack.pop()
            on_stack.remove(member)
            component.append(member)
            if member == node:
                break
        component.sort()
        if len(component) > 1 or (
            len(component) == 1 and component[0] in graph.get(component[0], ())
        ):
            cycles.append(tuple(component))

    for node in sorted(graph):
        if node not in indices:
            strongconnect(node)
    cycles.sort()
    return cycles


def python_import_roots(root: Path, files: Sequence[Path]) -> tuple[Path, ...]:
    resolved_root = root.resolve()
    package_dirs = {
        path.parent.resolve()
        for path in files
        if path.name == "__init__.py" and rel_posix(resolved_root, path) is not None
    }
    roots = {resolved_root}
    for package_dir in package_dirs:
        parent = package_dir.parent
        if parent in package_dirs:
            continue
        if rel_posix(resolved_root, parent) is None and parent != resolved_root:
            continue
        roots.add(parent)
    for path in files:
        current = path.parent.resolve()
        while current != resolved_root:
            parent = current.parent
            if current not in package_dirs:
                roots.add(current)
            if current not in package_dirs and parent not in package_dirs:
                roots.add(parent)
            current = parent
    return tuple(sorted(roots))


def module_name_for(path: Path, import_root: Path) -> str | None:
    try:
        relative = path.resolve().relative_to(import_root.resolve())
    except ValueError:
        return None
    parts = list(relative.with_suffix("").parts)
    if not parts:
        return None
    if parts[-1] == "__init__":
        parts = parts[:-1]
    if not parts:
        return None
    return ".".join(parts)


def python_root_maps(
    root: Path, files: Sequence[Path]
) -> tuple[tuple[Path, dict[str, str]], ...]:
    maps: dict[Path, dict[str, str]] = {
        import_root: {} for import_root in python_import_roots(root, files)
    }
    for path in files:
        relative = rel_posix(root, path)
        if relative is None:
            continue
        for import_root, mapping in maps.items():
            name = module_name_for(path, import_root)
            if name is not None:
                mapping[name] = relative
    return tuple(
        sorted(maps.items(), key=lambda item: len(item[0].parts), reverse=True)
    )


def modules_for_source(
    path: Path, root_maps: Sequence[tuple[Path, dict[str, str]]]
) -> dict[str, str]:
    merged: dict[str, str] = {}
    resolved = path.resolve()
    for import_root, mapping in reversed(root_maps):
        try:
            _ = resolved.relative_to(import_root.resolve())
        except ValueError:
            continue
        merged.update(mapping)
    return merged


def resolve_python_name(name: str, modules: Mapping[str, str]) -> str | None:
    current = name
    while current:
        target = modules.get(current)
        if target is not None:
            return target
        if "." not in current:
            return None
        current = current.rsplit(".", 1)[0]
    return None


def python_package(rel: str) -> str:
    path = Path(rel)
    if path.name == "__init__.py":
        parent = path.parent.as_posix()
        return "" if parent == "." else parent.replace("/", ".")
    parent = path.parent.as_posix()
    return "" if parent == "." else parent.replace("/", ".")


def add_plain_imports(
    node: ast.Import, modules: Mapping[str, str], targets: set[str]
) -> None:
    for alias in node.names:
        resolved = resolve_python_name(alias.name, modules)
        if resolved is not None:
            targets.add(resolved)


def add_from_imports(
    node: ast.ImportFrom,
    *,
    package: str,
    source: str,
    modules: Mapping[str, str],
    targets: set[str],
) -> None:
    base = python_from_base(package, node)
    if base is None:
        return
    imported = False
    for alias in node.names:
        if alias.name == "*":
            continue
        child = f"{base}.{alias.name}" if base else alias.name
        resolved = resolve_python_name(child, modules)
        if resolved is None or resolved == source:
            continue
        targets.add(resolved)
        imported = True
    if imported or not base:
        return
    resolved_base = resolve_python_name(base, modules)
    if resolved_base is not None:
        targets.add(resolved_base)


def python_file_targets(
    path: Path, source: str, modules: Mapping[str, str]
) -> list[str] | None:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
    except (OSError, SyntaxError, UnicodeDecodeError):
        return None
    targets: set[str] = set()
    package = python_package(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            add_plain_imports(node, modules, targets)
        elif isinstance(node, ast.ImportFrom):
            add_from_imports(
                node,
                package=package,
                source=source,
                modules=modules,
                targets=targets,
            )
    return sorted(targets)


def python_edges(root: Path, files: Sequence[Path]) -> dict[str, list[str]]:
    root_maps = python_root_maps(root, files)
    graph: dict[str, list[str]] = {}
    for path in files:
        source = rel_posix(root, path)
        if source is None:
            continue
        graph[source] = []
    for path in files:
        source = rel_posix(root, path)
        if source is None:
            continue
        targets = python_file_targets(path, source, modules_for_source(path, root_maps))
        if targets is None:
            raise GraphError(f"unreadable python source: {source}")
        graph[source] = targets
    return graph


def python_from_base(package: str, node: ast.ImportFrom) -> str | None:
    if node.level == 0:
        return node.module or ""
    parts = package.split(".") if package else []
    climb = node.level - 1
    if climb > len(parts):
        return None
    if climb:
        parts = parts[:-climb]
    if node.module:
        parts.extend(node.module.split("."))
    return ".".join(parts)


def ts_specs(spec: str) -> tuple[str, ...]:
    rewritten = [spec]
    for source_suffix, target_suffix in TS_JS_TO_TS:
        if spec.endswith(source_suffix):
            stem = spec[: -len(source_suffix)]
            rewritten.extend((stem + target_suffix, stem))
    return tuple(rewritten)


def resolve_ts_candidate(root: Path, source: Path, spec: str) -> str | None:
    if not spec.startswith((".", "/")):
        return None
    base = (source.parent / spec).resolve()
    candidates = [Path(str(base) + suffix) if suffix else base for suffix in TS_RESOLVE]
    if base.is_dir() or not base.suffix:
        candidates.extend(base / name for name in TS_INDEX)
    for candidate in candidates:
        if candidate.is_file():
            return rel_posix(root, candidate)
    return None


def resolve_ts(root: Path, source: Path, spec: str) -> str | None:
    for item in ts_specs(spec):
        resolved = resolve_ts_candidate(root, source, item)
        if resolved is not None:
            return resolved
    return None


REGEX_PREFIX = frozenset("([{=,:;!&|?~^%*+-<>")
REGEX_KEYWORDS = frozenset(
    {
        "return",
        "throw",
        "typeof",
        "void",
        "case",
        "in",
        "yield",
        "await",
        "else",
        "do",
        "new",
        "delete",
    }
)


def starts_regex(text: str, index: int) -> bool:
    if text[index] != "/":
        return False
    nxt = text[index + 1] if index + 1 < len(text) else ""
    if nxt in {"/", "*"}:
        return False
    cursor = index - 1
    while cursor >= 0 and text[cursor] in {" ", "\t", "\r"}:
        cursor -= 1
    if cursor < 0 or text[cursor] == "\n":
        return True
    if text[cursor] in REGEX_PREFIX:
        return True
    end = cursor + 1
    while cursor >= 0 and (text[cursor].isalnum() or text[cursor] == "_"):
        cursor -= 1
    return text[cursor + 1 : end] in REGEX_KEYWORDS


def skip_regex(text: str, start: int, out: list[str] | None = None) -> int:
    if out is not None:
        out.append(text[start])
    index = start + 1
    length = len(text)
    while index < length:
        char = text[index]
        if out is not None:
            out.append(char)
        if char == "\\" and index + 1 < length:
            if out is not None:
                out.append(text[index + 1])
            index += 2
            continue
        index += 1
        if char == "/":
            break
    while index < length and text[index].isalpha():
        if out is not None:
            out.append(text[index])
        index += 1
    return index


def skip_quoted(text: str, start: int, out: list[str]) -> int:
    quote = text[start]
    out.append(quote)
    index = start + 1
    length = len(text)
    while index < length:
        char = text[index]
        out.append(char)
        if char == "\\" and index + 1 < length:
            out.append(text[index + 1])
            index += 2
            continue
        index += 1
        if char == quote:
            break
    return index


def quoted_spans(text: str) -> tuple[tuple[int, int], ...]:
    spans: list[tuple[int, int]] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        if starts_regex(text, index):
            start = index
            index = skip_regex(text, index)
            spans.append((start, index))
            continue
        if char not in {'"', "'", "`"}:
            index += 1
            continue
        start = index
        quote = char
        index += 1
        while index < length:
            if text[index] == "\\" and index + 1 < length:
                index += 2
                continue
            if text[index] == quote:
                index += 1
                break
            index += 1
        spans.append((start, index))
    return tuple(spans)


def match_in_quotes(start: int, spans: Sequence[tuple[int, int]]) -> bool:
    return any(begin <= start < end for begin, end in spans)


def skip_line_comment(text: str, start: int) -> int:
    index = start + 2
    while index < len(text) and text[index] != "\n":
        index += 1
    return index


def skip_block_comment(text: str, start: int) -> int:
    index = start + 2
    length = len(text)
    while index + 1 < length and not (text[index] == "*" and text[index + 1] == "/"):
        index += 1
    return min(length, index + 2)


def strip_c_comments(text: str) -> str:
    out: list[str] = []
    index = 0
    length = len(text)
    while index < length:
        char = text[index]
        nxt = text[index + 1] if index + 1 < length else ""
        if char in {'"', "'", "`"}:
            index = skip_quoted(text, index, out)
            continue
        if char == "/" and nxt == "/":
            index = skip_line_comment(text, index)
            continue
        if char == "/" and nxt == "*":
            index = skip_block_comment(text, index)
            continue
        if starts_regex(text, index):
            index = skip_regex(text, index, out)
            continue
        out.append(char)
        index += 1
    return "".join(out)


def read_source(path: Path, source: str) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as err:
        raise GraphError(f"unreadable source: {source}") from err


def ts_edges(root: Path, files: Sequence[Path]) -> dict[str, list[str]]:
    graph: dict[str, list[str]] = {}
    for path in files:
        source = rel_posix(root, path)
        if source is not None:
            graph[source] = []
    known = set(graph)
    for path in files:
        source = rel_posix(root, path)
        if source is None:
            continue
        text = strip_c_comments(read_source(path, source))
        spans = quoted_spans(text)
        targets: set[str] = set()
        for match in TS_IMPORT.finditer(text):
            if match_in_quotes(match.start(), spans):
                continue
            spec = match.group(1) or match.group(2) or match.group(3)
            if spec is None:
                continue
            resolved = resolve_ts(root, path, spec)
            if resolved is not None and resolved in known:
                targets.add(resolved)
        graph[source] = sorted(targets)
    return graph


def unique_suffix_match(spec: str, known: Sequence[str]) -> str | None:
    suffix = spec.replace("\\", "/")
    matches = [name for name in known if name == suffix or name.endswith("/" + suffix)]
    if len(matches) == 1:
        return matches[0]
    return None


def resolve_cpp(
    root: Path, source: Path, spec: str, known: Sequence[str]
) -> str | None:
    spec = spec.replace("\\", "/")
    candidates = (source.parent / spec, root / spec, root / "include" / spec)
    for candidate in candidates:
        if candidate.is_file():
            resolved = rel_posix(root, candidate)
            if resolved is not None:
                return resolved
    return unique_suffix_match(spec, known)


def cpp_edges(root: Path, files: Sequence[Path]) -> dict[str, list[str]]:
    graph: dict[str, list[str]] = {}
    for path in files:
        source = rel_posix(root, path)
        if source is not None:
            graph[source] = []
    known = tuple(sorted(graph))
    for path in files:
        source = rel_posix(root, path)
        if source is None:
            continue
        text = strip_c_comments(read_source(path, source))
        targets: set[str] = set()
        for line in text.splitlines():
            match = CPP_INCLUDE.match(line)
            if match is None:
                continue
            resolved = resolve_cpp(root, path, match.group(1), known)
            if resolved is not None and resolved in graph:
                targets.add(resolved)
        graph[source] = sorted(targets)
    return graph


def cycles_from_graph(language: str, graph: Mapping[str, Sequence[str]]) -> list[Cycle]:
    return [Cycle(language=language, nodes=nodes) for nodes in tarjan_cycles(graph)]


def find_cycles(root: Path) -> list[Cycle]:
    root = root.resolve()
    previous_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(previous_limit, 10000))
    try:
        return collect_cycles(root)
    finally:
        sys.setrecursionlimit(previous_limit)


def collect_cycles(root: Path) -> list[Cycle]:
    found: list[Cycle] = []
    found.extend(
        cycles_from_graph("python", python_edges(root, iter_files(root, PY_SUFFIXES)))
    )
    found.extend(
        cycles_from_graph("typescript", ts_edges(root, iter_files(root, TS_SUFFIXES)))
    )
    found.extend(
        cycles_from_graph("cpp", cpp_edges(root, iter_files(root, CPP_SUFFIXES)))
    )
    found.sort(key=lambda cycle: (cycle.language, cycle.nodes))
    return found


def format_cycle(cycle: Cycle) -> str:
    body = " -> ".join((*cycle.nodes, cycle.nodes[0]))
    return f"cycle: {cycle.language}: {body}"


def parse_root(argv: Sequence[str] | None = None) -> Path:
    tokens = tuple(sys.argv[1:] if argv is None else argv)
    if tokens in {("-h",), ("--help",)}:
        print("usage: check_cycles.py [--root PATH]")
        raise SystemExit(0)
    if not tokens:
        return Path.cwd()
    if len(tokens) == 2 and tokens[0] == "--root":
        return Path(tokens[1])
    raise TypeError("expected [--root PATH]")


def main(argv: Sequence[str] | None = None) -> int:
    try:
        root = parse_root(argv)
    except TypeError as err:
        print(f"check_cycles.py: {err}", file=sys.stderr)
        return 2
    if not root.is_dir():
        print(f"check_cycles.py: root is not a directory: {root}", file=sys.stderr)
        return 2
    try:
        cycles = find_cycles(root)
    except (GraphError, RecursionError, OSError) as err:
        print(f"check_cycles.py: {err}", file=sys.stderr)
        return 2
    for cycle in cycles:
        print(format_cycle(cycle))
    return 1 if cycles else 0


if __name__ == "__main__":
    raise SystemExit(main())
