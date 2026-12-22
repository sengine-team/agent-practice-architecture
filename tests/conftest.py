"""Shared git test repository helpers for architecture verifier tests."""

from __future__ import annotations

import subprocess
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Callable, Sequence
    from pathlib import Path


def run_git_cmd(repo: Path, args: Sequence[str]) -> str:
    """Run a git command inside repo and return stripped stdout."""
    completed = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return completed.stdout.strip()


def commit_file(repo: Path, rel_path: str, content: str, message: str) -> str:
    """Write a UTF-8 file, stage it, commit it, and return HEAD SHA."""
    target = repo / rel_path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    run_git_cmd(repo, ["add", rel_path])
    run_git_cmd(repo, ["commit", "-m", message])
    return run_git_cmd(repo, ["rev-parse", "HEAD"])


@pytest.fixture
def make_git_repo(tmp_path: Path) -> Callable[[str], Path]:
    """Create isolated git repositories configured with a deterministic author."""

    def factory(name: str = "repo") -> Path:
        repo = tmp_path / name
        repo.mkdir(parents=True, exist_ok=True)
        run_git_cmd(repo, ["init", "-q"])
        run_git_cmd(repo, ["config", "user.name", "Test Author"])
        run_git_cmd(repo, ["config", "user.email", "test@example.invalid"])
        return repo

    return factory
