from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_cycles.py"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(text, encoding="utf-8")


def run_cycles(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        check=False,
        capture_output=True,
        text=True,
    )


def test_acyclic_python_imports_report_no_cycles(tmp_path: Path) -> None:
    write(tmp_path / "pkg" / "__init__.py", "")
    write(tmp_path / "pkg" / "a.py", "from pkg import b\n")
    write(tmp_path / "pkg" / "b.py", "VALUE = 1\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_python_mutual_imports_are_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "pkg" / "__init__.py", "")
    write(tmp_path / "pkg" / "a.py", "from pkg import b\n")
    write(tmp_path / "pkg" / "b.py", "from pkg import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "pkg/a.py" in result.stdout
    assert "pkg/b.py" in result.stdout


def test_python_self_import_is_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "solo.py", "import solo\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "solo.py" in result.stdout


def test_python_relative_imports_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "pkg" / "__init__.py", "")
    write(tmp_path / "pkg" / "left.py", "from . import right\n")
    write(tmp_path / "pkg" / "right.py", "from . import left\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "pkg/left.py" in result.stdout
    assert "pkg/right.py" in result.stdout


def test_stdlib_imports_do_not_create_edges(tmp_path: Path) -> None:
    write(tmp_path / "app.py", "import json\nimport pathlib\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_typescript_relative_imports_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.ts", "import { b } from './b';\nexport const a = 1;\n")
    write(tmp_path / "src" / "b.ts", "import { a } from './a';\nexport const b = 2;\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_typescript_package_imports_are_ignored(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts", "import React from 'react';\nexport const a = 1;\n"
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_typescript_index_and_export_from_resolve(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.ts", "export { b } from './lib';\n")
    write(
        tmp_path / "src" / "lib" / "index.ts",
        "import { a } from '../a';\nexport const b = 1;\n",
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/lib/index.ts" in result.stdout


def test_cpp_quoted_includes_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "include" / "a.hpp", '#include "b.hpp"\n')
    write(tmp_path / "include" / "b.hpp", '#include "a.hpp"\n')
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "include/a.hpp" in result.stdout
    assert "include/b.hpp" in result.stdout


def test_cpp_system_includes_are_ignored(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "main.cpp", "#include <vector>\nint main() { return 0; }\n"
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_skipped_directories_are_not_scanned(tmp_path: Path) -> None:
    write(tmp_path / "node_modules" / "dep" / "a.ts", "import { b } from './b';\n")
    write(tmp_path / "node_modules" / "dep" / "b.ts", "import { a } from './a';\n")
    write(tmp_path / "ok.py", "VALUE = 1\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_three_node_python_cycle_is_one_component(tmp_path: Path) -> None:
    write(tmp_path / "a.py", "import b\n")
    write(tmp_path / "b.py", "import c\n")
    write(tmp_path / "c.py", "import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert result.stdout.count("cycle:") == 1
    assert "a.py" in result.stdout
    assert "b.py" in result.stdout
    assert "c.py" in result.stdout


def test_cli_exits_zero_when_acyclic(tmp_path: Path) -> None:
    write(tmp_path / "a.py", "VALUE = 1\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_cli_exits_one_and_prints_cycle(tmp_path: Path) -> None:
    write(tmp_path / "a.py", "import b\n")
    write(tmp_path / "b.py", "import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "cycle:" in result.stdout
    assert "a.py" in result.stdout
    assert "b.py" in result.stdout


def test_cli_missing_root_exits_two(tmp_path: Path) -> None:
    missing = tmp_path / "nope"
    result = run_cycles(missing)
    assert result.returncode == 2


def test_typescript_multiline_imports_form_a_cycle(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts",
        "import {\n  b,\n} from './b';\nexport const a = 1;\n",
    )
    write(
        tmp_path / "src" / "b.ts",
        "import {\n  a,\n} from './a';\nexport const b = 2;\n",
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_python_src_layout_imports_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "pkg" / "__init__.py", "")
    write(tmp_path / "src" / "pkg" / "a.py", "from pkg import b\n")
    write(tmp_path / "src" / "pkg" / "b.py", "from pkg import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/pkg/a.py" in result.stdout
    assert "src/pkg/b.py" in result.stdout


def test_unreadable_python_source_exits_two(tmp_path: Path) -> None:
    write(tmp_path / "broken.py", "def (\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 2


def test_typescript_js_specifiers_resolve_to_ts_sources(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts", "import { b } from './b.js';\nexport const a = 1;\n"
    )
    write(
        tmp_path / "src" / "b.ts", "import { a } from './a.js';\nexport const b = 2;\n"
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_typescript_dynamic_imports_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.ts", "export const a = import('./b');\n")
    write(tmp_path / "src" / "b.ts", "export const b = import('./a');\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_python_short_name_collision_keeps_local_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.py", "import b\n")
    write(tmp_path / "src" / "b.py", "import a\n")
    write(tmp_path / "other" / "a.py", "VALUE = 1\n")
    write(tmp_path / "other" / "b.py", "VALUE = 2\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.py" in result.stdout
    assert "src/b.py" in result.stdout


def test_typescript_regex_after_return_does_not_hide_imports(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts",
        'function f(): RegExp { return /"/; }\nimport { b } from "./b";\nexport const a = 1;\n',
    )
    write(
        tmp_path / "src" / "b.ts",
        'function f(): RegExp { return /"/; }\nimport { a } from "./a";\nexport const b = 2;\n',
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_typescript_regex_quotes_do_not_hide_imports(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts",
        'const re = /"/;\nimport { b } from "./b";\nexport const a = 1;\n',
    )
    write(
        tmp_path / "src" / "b.ts",
        'const re = /"/;\nimport { a } from "./a";\nexport const b = 2;\n',
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_typescript_import_text_in_string_is_ignored(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts",
        "const note = \"import { b } from './b'\";\nexport const a = 1;\n",
    )
    write(tmp_path / "src" / "b.ts", "import { a } from './a';\nexport const b = 2;\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 0
    assert "cycle:" not in result.stdout


def test_python_src_modules_without_packages_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.py", "import b\n")
    write(tmp_path / "src" / "b.py", "import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.py" in result.stdout
    assert "src/b.py" in result.stdout


def test_typescript_import_after_comment_markers_in_strings(tmp_path: Path) -> None:
    write(
        tmp_path / "src" / "a.ts",
        'const mark = "/*";\nimport { b } from "./b";\nconst end = "*/";\n',
    )
    write(
        tmp_path / "src" / "b.ts",
        'const mark = "/*";\nimport { a } from "./a";\nconst end = "*/";\n',
    )
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.ts" in result.stdout
    assert "src/b.ts" in result.stdout


def test_python_namespace_src_layout_imports_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "pkg" / "a.py", "from pkg import b\n")
    write(tmp_path / "src" / "pkg" / "b.py", "from pkg import a\n")
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/pkg/a.py" in result.stdout
    assert "src/pkg/b.py" in result.stdout


def test_cpp_include_directory_headers_form_a_cycle(tmp_path: Path) -> None:
    write(tmp_path / "src" / "a.cpp", '#include "b.hpp"\n')
    write(tmp_path / "include" / "b.hpp", '#include "a.cpp"\n')
    result = run_cycles(tmp_path)
    assert result.returncode == 1
    assert "src/a.cpp" in result.stdout
    assert "include/b.hpp" in result.stdout
