from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_adr_traceability.py"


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


def accepted_adr(
    *,
    applies_to: str = "src/boundary.py",
    enforced_by: str = "tests/test_boundary.py",
) -> str:
    return (
        "---\n"
        "status: accepted\n"
        "date: 2026-12-12\n"
        "applies_to:\n"
        f"  - {applies_to}\n"
        "enforced_by:\n"
        f"  - {enforced_by}\n"
        "---\n"
        "# Keep the boundary\n"
    )


def seed_boundary(tmp_path: Path) -> None:
    write(tmp_path / "src" / "boundary.py", "VALUE = 1\n")
    write(
        tmp_path / "tests" / "test_boundary.py",
        "def test_ok() -> None:\n    assert True\n",
    )


def run_adr(root: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--root", str(root)],
        check=False,
        capture_output=True,
        text=True,
    )


def test_accepted_adr_with_existing_targets_passes(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert result.stdout == ""


def test_missing_enforced_by_path_is_reported(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "architecture" / "0001-boundary.md", accepted_adr())
    write(tmp_path / "src" / "boundary.py", "VALUE = 1\n")
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "missing-enforced-by" in result.stdout


def test_missing_applies_to_target_is_reported(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    write(
        tmp_path / "tests" / "test_boundary.py",
        "def test_ok() -> None:\n    assert True\n",
    )
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "missing-applies-to" in result.stdout


def test_proposed_adr_is_ignored(tmp_path: Path) -> None:
    text = accepted_adr().replace("status: accepted", "status: proposed")
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", text)
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert result.stdout == ""


def test_adr_without_trace_fields_is_ignored(tmp_path: Path) -> None:
    write(
        tmp_path / "docs" / "decisions" / "0001-plain.md",
        "---\nstatus: accepted\ndate: 2026-12-12\n---\n# Plain\n",
    )
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert result.stdout == ""


def test_glob_applies_to_matches_existing_files(tmp_path: Path) -> None:
    write(
        tmp_path / "docs" / "architecture" / "0002-glob.md",
        accepted_adr(applies_to="src/*.py", enforced_by="tests/test_boundary.py"),
    )
    seed_boundary(tmp_path)
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert result.stdout == ""


def test_unreviewed_edit_to_protected_path_is_flagged(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    write(tmp_path / "src" / "boundary.py", "VALUE = 2\n")
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "unreviewed-edit" in result.stdout
    assert "src/boundary.py" in result.stdout


def test_edit_reviewed_when_adr_also_changes(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    write(tmp_path / "src" / "boundary.py", "VALUE = 2\n")
    write(
        tmp_path / "docs" / "decisions" / "0001-boundary.md",
        accepted_adr() + "\nReviewed the boundary edit.\n",
    )
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert "unreviewed-edit" not in result.stdout


def test_unrelated_edit_is_not_flagged(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    write(tmp_path / "src" / "other.py", "VALUE = 1\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    write(tmp_path / "src" / "other.py", "VALUE = 2\n")
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert result.stdout == ""


def test_cli_exits_one_on_missing_target(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "missing-" in result.stdout


def test_cli_exits_zero_when_traceable(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    result = run_adr(tmp_path)
    assert result.returncode == 0


def test_committed_protected_edit_is_flagged_from_branch_base(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    git(tmp_path, "checkout", "-b", "work")
    write(tmp_path / "src" / "boundary.py", "VALUE = 2\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "edit boundary")
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "unreviewed-edit" in result.stdout


def test_utf8_bom_frontmatter_is_parsed(tmp_path: Path) -> None:
    path = tmp_path / "docs" / "decisions" / "0001-boundary.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_bytes(b"\xef\xbb\xbf" + accepted_adr().encode("utf-8"))
    result = run_adr(tmp_path)
    assert result.returncode == 1
    assert "missing-applies-to" in result.stdout


def test_unreadable_adr_exits_two(tmp_path: Path) -> None:
    path = tmp_path / "docs" / "decisions" / "0001-boundary.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    _ = path.write_bytes(b"\xff\xfe not utf-8")
    seed_boundary(tmp_path)
    result = run_adr(tmp_path)
    assert result.returncode == 2


def test_invalid_git_metadata_exits_two(tmp_path: Path) -> None:
    write(tmp_path / ".git", "not a git directory\n")
    write(tmp_path / "docs" / "decisions" / "0001-boundary.md", accepted_adr())
    seed_boundary(tmp_path)
    result = run_adr(tmp_path)
    assert result.returncode == 2


def test_star_glob_does_not_match_nested_path(tmp_path: Path) -> None:
    init_repo(tmp_path)
    write(
        tmp_path / "docs" / "decisions" / "0001-boundary.md",
        accepted_adr(applies_to="src/*.py"),
    )
    seed_boundary(tmp_path)
    write(tmp_path / "src" / "nested" / "deep.py", "VALUE = 1\n")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "-m", "seed")
    write(tmp_path / "src" / "nested" / "deep.py", "VALUE = 2\n")
    result = run_adr(tmp_path)
    assert result.returncode == 0
    assert "unreviewed-edit" not in result.stdout
