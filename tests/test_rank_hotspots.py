"""Unit tests for scripts/rank_hotspots.py."""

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
SCRIPT = REPO_ROOT / "scripts" / "rank_hotspots.py"


def run_hotspot_cli(args: Sequence[str]) -> subprocess.CompletedProcess[str]:
    """Invoke rank_hotspots.py via subprocess and capture output."""
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        check=False,
        capture_output=True,
        text=True,
    )


def test_single_pass_churn_complexity_ranking_and_rename_rollup(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("hotspots")
    complex_code = (
        "def classify(value: int) -> int:\n"
        "    if value < 0:\n"
        "        return -1\n"
        "    if value == 0:\n"
        "        return 0\n"
        "    for step in range(value):\n"
        "        if step % 2 == 0 and step > 1:\n"
        "            return step\n"
        "    return 1\n"
    )
    commit_file(repo, "src/simple.py", "VALUE = 1\n", "add simple")
    commit_file(repo, "src/old_engine.py", complex_code, "add engine 1")
    commit_file(repo, "src/old_engine.py", complex_code + "# rev 2\n", "edit engine 2")
    run_git_cmd(repo, ["mv", "src/old_engine.py", "src/engine.py"])
    run_git_cmd(repo, ["commit", "-m", "rename engine"])
    commit_file(repo, "src/engine.py", complex_code + "# rev 4\n", "edit engine 4")

    proc = run_hotspot_cli(["--repo", str(repo), "--since", "all", "--format", "json"])
    assert proc.returncode == 0, proc.stderr + proc.stdout
    report = json.loads(proc.stdout)
    assert report["ok"] is True
    rows = report["hotspots"]
    assert rows[0]["path"] == "src/engine.py"
    assert rows[0]["churn"] == 4
    assert rows[0]["complexity"] >= 6
    assert rows[0]["score"] == rows[0]["churn"] * rows[0]["complexity"]
    assert rows[1]["path"] == "src/simple.py"


def test_metric_modes_and_measure_json_override(
    make_git_repo: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    repo = make_git_repo("metrics")
    big_flat = "\n".join(f"LINE_{idx} = {idx}" for idx in range(60)) + "\n"
    branchy = (
        "def check(a: int, b: int) -> int:\n"
        "    if a > 0 and b > 0:\n"
        "        return 1\n"
        "    if a < 0 or b < 0:\n"
        "        return -1\n"
        "    return 0\n"
    )
    commit_file(repo, "src/flat.py", big_flat, "flat")
    commit_file(repo, "src/branchy.py", branchy, "branchy")

    by_size = json.loads(
        run_hotspot_cli(
            ["--repo", str(repo), "--metric", "size", "--format", "json"]
        ).stdout
    )
    assert by_size["hotspots"][0]["path"] == "src/flat.py"

    by_complexity = json.loads(
        run_hotspot_cli(
            ["--repo", str(repo), "--metric", "complexity", "--format", "json"]
        ).stdout
    )
    assert by_complexity["hotspots"][0]["path"] == "src/branchy.py"

    measure_file = tmp_path / "measure.json"
    measure_file.write_text(
        json.dumps({"counts": {"functions": {"src/flat.py::big": 25}}}),
        encoding="utf-8",
    )
    with_measure = json.loads(
        run_hotspot_cli(
            [
                "--repo",
                str(repo),
                "--measure-json",
                str(measure_file),
                "--format",
                "json",
            ]
        ).stdout
    )
    assert with_measure["hotspots"][0]["path"] == "src/flat.py"
    assert with_measure["hotspots"][0]["complexity"] == 25


def test_sprawl_filtering_and_disjoint_charters_pass(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("disjoint")
    sprawl_toml = (
        "[growth]\n"
        'source = ["src/**"]\n'
        'tests = ["tests/**"]\n'
        'generated = ["src/gen/**"]\n'
        'vendor = ["vendor/**"]\n\n'
        "[[module]]\n"
        'name = "billing"\n'
        'paths = ["src/billing/**"]\n'
        'tests = ["tests/billing/**"]\n\n'
        "[[module]]\n"
        'name = "notify"\n'
        'paths = ["src/notify/**"]\n'
        'tests = ["tests/notify/**"]\n'
    )
    commit_file(repo, "agent-practice-sprawl.toml", sprawl_toml, "config")
    commit_file(repo, "src/billing/a.py", "x = 1\n", "billing")
    commit_file(repo, "src/notify/b.sh", "if true; then echo ok; fi\n", "notify")
    commit_file(repo, "src/gen/skip.py", "z = 1\n", "gen")
    commit_file(repo, "tests/billing/test_a.py", "assert True\n", "test")

    proc = run_hotspot_cli(["--repo", str(repo), "--format", "json"])
    assert proc.returncode == 0
    report = json.loads(proc.stdout)
    assert report["overlaps"] == []
    paths = [row["path"] for row in report["hotspots"]]
    assert "src/billing/a.py" in paths
    assert "src/notify/b.sh" in paths
    assert "src/gen/skip.py" not in paths
    assert "tests/billing/test_a.py" not in paths

    only_notify = run_hotspot_cli(
        ["--repo", str(repo), "--module", "notify", "--format", "json"]
    )
    assert only_notify.returncode == 0
    notify_rows = json.loads(only_notify.stdout)["hotspots"]
    assert [row["path"] for row in notify_rows] == ["src/notify/b.sh"]
    assert notify_rows[0]["module"] == "notify"

    overlaps_only = run_hotspot_cli(["--repo", str(repo), "--overlaps-only"])
    assert overlaps_only.returncode == 0
    assert "Charter overlaps (PASS):" in overlaps_only.stdout


def test_overlapping_module_globs_flag_file_and_static_overlaps(
    make_git_repo: Callable[[str], Path],
) -> None:
    repo = make_git_repo("overlaps")
    sprawl_toml = (
        "[growth]\n"
        'source = ["src/**"]\n\n'
        "[[module]]\n"
        'name = "core"\n'
        'paths = ["src/core/**"]\n'
        'tests = ["tests/core/**"]\n\n'
        "[[module]]\n"
        'name = "payments"\n'
        'paths = ["src/core/payments/**", "src/planned/**"]\n'
        'tests = ["tests/core/payments/**"]\n\n'
        "[[module]]\n"
        'name = "future"\n'
        'paths = ["src/planned/sub/**"]\n'
    )
    commit_file(repo, "agent-practice-sprawl.toml", sprawl_toml, "config")
    commit_file(repo, "src/core/payments/pay.py", "x = 1\n", "pay")
    commit_file(repo, "tests/core/payments/test_pay.py", "assert True\n", "test")

    proc = run_hotspot_cli(["--repo", str(repo), "--overlaps-only", "--format", "json"])
    assert proc.returncode == 1
    report = json.loads(proc.stdout)
    assert report["ok"] is False
    kinds = {entry["kind"] for entry in report["overlaps"]}
    assert "file-paths" in kinds
    assert "file-tests" in kinds
    assert "glob-paths" in kinds
    # Committed file overlap should not be duplicated as a static glob-paths finding.
    glob_subjects = [
        e["subject"] for e in report["overlaps"] if e["kind"] == "glob-paths"
    ]
    assert any("src/planned/sub" in subject for subject in glob_subjects)
    assert not any("src/core/payments" in subject for subject in glob_subjects)

    allowed = run_hotspot_cli(
        ["--repo", str(repo), "--allow-overlaps", "--format", "json"]
    )
    assert allowed.returncode == 0
    assert json.loads(allowed.stdout)["overlaps"]


def test_no_sprawl_empty_repo_and_cli_error_codes(
    make_git_repo: Callable[[str], Path],
    tmp_path: Path,
) -> None:
    empty_repo = make_git_repo("empty")
    empty_res = run_hotspot_cli(["--repo", str(empty_repo), "--format", "json"])
    assert empty_res.returncode == 0
    assert json.loads(empty_res.stdout)["hotspots"] == []

    missing_cfg = run_hotspot_cli(["--repo", str(empty_repo), "--overlaps-only"])
    assert missing_cfg.returncode == 2

    conflict = run_hotspot_cli(
        ["--repo", str(empty_repo), "--overlaps-only", "--no-sprawl"]
    )
    assert conflict.returncode == 2

    bad_top = run_hotspot_cli(["--repo", str(empty_repo), "--top", "-1"])
    assert bad_top.returncode == 2

    plain_dir = tmp_path / "not-git"
    plain_dir.mkdir()
    not_git = run_hotspot_cli(["--repo", str(plain_dir)])
    assert not_git.returncode == 2


def test_refactor_and_boundary_skills_invoke_hotspot_cli() -> None:
    refactor_skill = (
        REPO_ROOT / "plugin/skills/refactor-into-modules/SKILL.md"
    ).read_text(encoding="utf-8")
    boundary_skill = (
        REPO_ROOT / "plugin/skills/design-module-boundaries/SKILL.md"
    ).read_text(encoding="utf-8")
    assert "scripts/rank_hotspots.py" in refactor_skill
    assert "scripts/rank_hotspots.py" in boundary_skill
