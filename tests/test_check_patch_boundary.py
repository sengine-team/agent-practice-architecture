"""Unit tests for scripts/check_patch_boundary.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from conftest import commit_file, run_git_cmd

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "scripts" / "check_patch_boundary.py"


def run_boundary_cli(args: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Invoke check_patch_boundary.py via subprocess and capture output."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def test_in_scope_committed_staged_unstaged_and_untracked_pass(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("in-scope")
    base = commit_file(
        repo, "src/billing/core.py", "def total() -> int:\n    return 1\n", "init"
    )
    commit_file(
        repo, "src/billing/core.py", "def total() -> int:\n    return 2\n", "update"
    )
    (repo / "src/billing/tax.py").write_text("RATE = 0.1\n", encoding="utf-8")
    run_git_cmd(repo, ["add", "src/billing/tax.py"])
    (repo / "src/billing/core.py").write_text(
        "def total() -> int:\n    return 3\n", encoding="utf-8"
    )
    (repo / "src/billing/notes.py").write_text("NOTE = 'ok'\n", encoding="utf-8")

    proc = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--base",
            base,
            "--allow",
            "src/billing/**",
            "--format",
            "json",
        ]
    )
    assert proc.returncode == 0, proc.stderr + proc.stdout
    report = json.loads(proc.stdout)
    assert report["ok"] is True
    assert report["violations"] == []
    assert report["in_scope"] == [
        "src/billing/core.py",
        "src/billing/notes.py",
        "src/billing/tax.py",
    ]


def test_out_of_scope_edit_fails_with_exit_one(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("out-of-scope")
    commit_file(repo, "src/billing/core.py", "x = 1\n", "init")
    commit_file(repo, "src/other/app.py", "y = 1\n", "other")
    (repo / "src/other/app.py").write_text("y = 2\n", encoding="utf-8")

    proc = run_boundary_cli(
        ["--repo", str(repo), "--allow", "src/billing/**", "--format", "json"]
    )
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["ok"] is False
    assert len(report["violations"]) == 1
    assert report["violations"][0]["kind"] == "out-of-scope"
    assert report["violations"][0]["path"] == "src/other/app.py"


def test_single_star_glob_does_not_cross_subdirectories(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("star-boundary")
    commit_file(repo, "scripts/top.py", "x = 1\n", "init")
    nested = repo / "scripts/nested/deep.py"
    nested.parent.mkdir(parents=True, exist_ok=True)
    nested.write_text("x = 2\n", encoding="utf-8")

    proc = run_boundary_cli(
        ["--repo", str(repo), "--allow", "scripts/*", "--format", "json"]
    )
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["violations"][0]["path"] == "scripts/nested/deep.py"
    assert report["violations"][0]["kind"] == "out-of-scope"


def test_exclude_overrides_broad_allow(make_git_repo: Callable[[str], Path]) -> None:
    repo = make_git_repo("exclude")
    commit_file(repo, "src/billing/secret.py", "KEY = 'a'\n", "init")
    (repo / "src/billing/secret.py").write_text("KEY = 'b'\n", encoding="utf-8")

    proc = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "src/billing/**",
            "--exclude",
            "src/billing/secret.py",
            "--format",
            "json",
        ]
    )
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["violations"][0]["kind"] == "excluded"


def test_shared_contract_and_generated_drift_rules(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("contracts")
    commit_file(repo, "proto/order.proto", "message Order {}\n", "proto")
    commit_file(repo, "gen/order_pb2.py", "VERSION = 1\n", "gen")

    (repo / "proto/order.proto").write_text(
        "message Order { int32 id = 1; }\n", encoding="utf-8"
    )
    blocked = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "proto/**",
            "--contract",
            "proto/**",
            "--format",
            "json",
        ]
    )
    assert blocked.returncode == 1
    assert json.loads(blocked.stdout)["violations"][0]["kind"] == "shared-contract"

    missing_gen = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "proto/**",
            "--contract",
            "proto/**",
            "--generated",
            "gen/**",
            "--allow-contract-change",
            "--allow-generated-change",
            "--format",
            "json",
        ]
    )
    assert missing_gen.returncode == 1
    assert json.loads(missing_gen.stdout)["violations"][0]["kind"] == "generated-drift"

    (repo / "gen/order_pb2.py").write_text("VERSION = 2\n", encoding="utf-8")
    paired_ok = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "src/**",
            "--contract",
            "proto/**",
            "--generated",
            "gen/**",
            "--allow-contract-change",
            "--allow-generated-change",
            "--format",
            "json",
        ]
    )
    assert paired_ok.returncode == 0
    assert json.loads(paired_ok.stdout)["ok"] is True


def test_direct_generated_edit_without_contract_flags_drift(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("gen-only")
    commit_file(repo, "proto/api.proto", "message Api {}\n", "proto")
    commit_file(repo, "gen/api_pb2.py", "V = 1\n", "gen")
    (repo / "gen/api_pb2.py").write_text("V = 2\n", encoding="utf-8")

    direct = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "gen/**",
            "--generated",
            "gen/**",
            "--format",
            "json",
        ]
    )
    assert direct.returncode == 1
    assert json.loads(direct.stdout)["violations"][0]["kind"] == "generated-drift"

    unpaired = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--allow",
            "src/**",
            "--contract",
            "proto/**",
            "--generated",
            "gen/**",
            "--allow-generated-change",
            "--format",
            "json",
        ]
    )
    assert unpaired.returncode == 1
    assert json.loads(unpaired.stdout)["violations"][0]["kind"] == "generated-drift"


def test_rename_checks_both_old_and_new_paths(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("rename")
    commit_file(
        repo, "src/billing/invoice.py", "def run() -> int:\n    return 42\n", "init"
    )
    (repo / "src/other").mkdir(parents=True, exist_ok=True)
    run_git_cmd(repo, ["mv", "src/billing/invoice.py", "src/other/invoice.py"])

    proc = run_boundary_cli(
        ["--repo", str(repo), "--allow", "src/billing/**", "--format", "json"]
    )
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert "src/billing/invoice.py" in report["checked_paths"]
    assert "src/other/invoice.py" in report["checked_paths"]
    assert report["violations"][0]["path"] == "src/other/invoice.py"


def test_sprawl_module_loading_and_tests_flag(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("sprawl-mod")
    sprawl_toml = (
        "[growth]\n"
        'generated = ["gen/**"]\n\n'
        "[[module]]\n"
        'name = "billing"\n'
        'paths = ["src/billing/**"]\n'
        'tests = ["tests/billing/**"]\n'
    )
    commit_file(repo, "agent-practice-sprawl.toml", sprawl_toml, "config")
    commit_file(repo, "src/billing/core.py", "x = 1\n", "core")
    commit_file(repo, "tests/billing/test_core.py", "assert True\n", "tests")
    commit_file(repo, "gen/out.py", "y = 1\n", "gen")

    (repo / "tests/billing/test_core.py").write_text(
        "assert 1 == 1\n", encoding="utf-8"
    )
    without_tests = run_boundary_cli(
        ["--repo", str(repo), "--module", "billing", "--format", "json"]
    )
    assert without_tests.returncode == 1

    with_tests = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--module",
            "billing",
            "--include-tests",
            "--format",
            "json",
        ]
    )
    assert with_tests.returncode == 0

    (repo / "gen/out.py").write_text("y = 2\n", encoding="utf-8")
    with_gen_edit = run_boundary_cli(
        [
            "--repo",
            str(repo),
            "--module",
            "billing",
            "--include-tests",
            "--format",
            "json",
        ]
    )
    assert with_gen_edit.returncode == 1
    assert (
        json.loads(with_gen_edit.stdout)["violations"][0]["kind"] == "generated-drift"
    )


def test_directory_allow_and_no_untracked_and_errors(
    make_git_repo: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    repo = make_git_repo("edge-cases")
    commit_file(repo, "src/mod/a.py", "a = 1\n", "init")
    (repo / "src/mod/a.py").write_text("a = 2\n", encoding="utf-8")
    (repo / "outside.txt").write_text("extra\n", encoding="utf-8")

    dir_ok = run_boundary_cli(
        ["--repo", str(repo), "--allow", "src/mod", "--no-untracked"]
    )
    assert dir_ok.returncode == 0
    assert dir_ok.stdout.startswith("PASS:")

    no_allow = run_boundary_cli(["--repo", str(repo)])
    assert no_allow.returncode == 2

    bad_base = run_boundary_cli(
        ["--repo", str(repo), "--base", "does-not-exist", "--allow", "src/**"]
    )
    assert bad_base.returncode == 2

    not_repo = tmp_path / "plain-dir"
    not_repo.mkdir()
    not_git = run_boundary_cli(["--repo", str(not_repo), "--allow", "src/**"])
    assert not_git.returncode == 2


def test_work_within_a_module_skill_invokes_boundary_cli() -> None:
    skill = (REPO_ROOT / "plugin/skills/work-within-a-module/SKILL.md").read_text(
        encoding="utf-8"
    )
    assert "scripts/check_patch_boundary.py" in skill
