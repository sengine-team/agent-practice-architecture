from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_scope_budget.py"

PLAN = """# Plan

## Complexity budget

| Item | Budget | Planned | Over by | Reason |
|---|---|---|---|---|
| New modules or packages | 1 | 1 | 0 | |
| New external services or daemons | 0 | 0 | 0 | |
| New protocols or wire formats (shared contracts only) | 0 | 0 | 0 | |
| New abstraction layers or wrappers around a framework | 0 | 0 | 0 | |
| New lines, estimated | 20 | 10 | 0 | |

## Library search

not needed: fixture plan for the scope-budget reconciler
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_text(text, encoding="utf-8")


def git(repo: Path, *args: str) -> None:
    _ = subprocess.run(
        ["git", *args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


def init_repo(repo: Path) -> None:
    git(repo, "init")
    git(repo, "config", "user.email", "test@example.com")
    git(repo, "config", "user.name", "Test")
    git(repo, "config", "commit.gpgsign", "false")


def run_budget(root: Path, plan: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            str(SCRIPT),
            "--root",
            str(root),
            "--plan",
            str(plan),
        ],
        check=False,
        capture_output=True,
        text=True,
    )


def seed_repo(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "README.md", "seed\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")


def test_parse_budget_reads_numeric_limits(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "pkg" / "__init__.py", "VALUE = 1\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 0
    assert result.stdout == ""


def test_diff_within_budget_passes(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "pkg" / "__init__.py", "VALUE = 1\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 0
    assert result.stdout == ""


def test_new_modules_over_budget_fail(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "alpha" / "__init__.py", "A = 1\n")
    write(tmp_path / "beta" / "__init__.py", "B = 1\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-modules" in result.stdout


def test_new_lines_over_budget_fail(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "big.py", "\n".join(f"x{i} = {i}" for i in range(30)) + "\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-lines" in result.stdout


def test_new_service_file_over_zero_budget_fails(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "docker-compose.yml", "services: {}\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-services" in result.stdout


def test_new_protocol_file_over_zero_budget_fails(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "schema.proto", 'syntax = "proto3";\n')
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-protocols" in result.stdout


def test_unset_line_budget_skips_line_check(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "big.py", "\n".join(f"x{i} = {i}" for i in range(30)) + "\n")
    plan = PLAN.replace(
        "| New lines, estimated | 20 | 10 | 0 | |",
        "| New lines, estimated | unset | 25 | 0 | |",
    )
    write(tmp_path / "plan.md", plan)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 0
    assert "new-lines" not in result.stdout


def test_missing_budget_table_is_an_error(tmp_path: Path) -> None:
    write(tmp_path / "plan.md", "# Plan\n\nNo budget here.\n")
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 2
    assert "Complexity budget" in result.stderr


def test_cli_exits_one_when_over_budget(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "alpha" / "__init__.py", "A = 1\n")
    write(tmp_path / "beta" / "__init__.py", "B = 1\n")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-modules" in result.stdout


def test_cli_exits_two_when_plan_missing(tmp_path: Path) -> None:
    result = run_budget(tmp_path, tmp_path / "missing.md")
    assert result.returncode == 2


def test_new_file_in_existing_package_is_not_a_new_module(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "pkg" / "__init__.py", "VALUE = 1\n")
    write(tmp_path / "README.md", "seed\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    write(tmp_path / "pkg" / "extra.py", "EXTRA = 1\n")
    plan = PLAN.replace(
        "| New modules or packages | 1 | 1 | 0 | |",
        "| New modules or packages | 0 | 0 | 0 | |",
    )
    write(tmp_path / "plan.md", plan)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 0
    assert "new-modules" not in result.stdout


def test_committed_new_modules_are_counted_from_branch_base(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    git(tmp_path, "checkout", "-b", "work")
    write(tmp_path / "alpha" / "__init__.py", "A = 1\n")
    write(tmp_path / "beta" / "__init__.py", "B = 1\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "add packages")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-modules" in result.stdout


def test_detached_head_still_counts_committed_modules(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    git(tmp_path, "checkout", "-b", "work")
    write(tmp_path / "alpha" / "__init__.py", "A = 1\n")
    write(tmp_path / "beta" / "__init__.py", "B = 1\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "add packages")
    git(tmp_path, "checkout", "--detach", "HEAD")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 1
    assert "new-modules" in result.stdout


def test_unreadable_untracked_file_exits_two(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    _ = (tmp_path / "bad.py").write_bytes(b"\xff\xfe")
    write(tmp_path / "plan.md", PLAN)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 2


def test_untracked_plan_is_excluded_from_line_budget(tmp_path: Path) -> None:
    seed_repo(tmp_path)
    write(tmp_path / "tiny.py", "VALUE = 1\n")
    plan = PLAN.replace(
        "| New lines, estimated | 20 | 10 | 0 | |",
        "| New lines, estimated | 5 | 1 | 0 | |",
    )
    write(tmp_path / "plan.md", plan)
    result = run_budget(tmp_path, tmp_path / "plan.md")
    assert result.returncode == 0
    assert "new-lines" not in result.stdout
