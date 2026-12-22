"""Publish one immutable local marketplace and switch the current symlink."""

from __future__ import annotations

import hashlib
import os
import shutil
import stat
import sys
import tempfile
from pathlib import Path


def tree_hash(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        if path == root / ".build-marker":
            continue
        mode = path.lstat().st_mode
        relative = os.fsencode(path.relative_to(root))
        digest.update(relative + b"\0" + str(mode).encode() + b"\0")
        if stat.S_ISLNK(mode):
            target = os.readlink(path)
            if os.path.isabs(target) or not path.resolve(strict=True).is_relative_to(
                root
            ):
                raise ValueError(f"Link escapes the staged plugin: {path}")
            digest.update(os.fsencode(target) + b"\0")
        elif stat.S_ISREG(mode):
            digest.update(hashlib.sha256(path.read_bytes()).digest())
        elif not stat.S_ISDIR(mode):
            raise ValueError(f"Unsupported file in plugin: {path}")
    return digest.hexdigest()


def publish(source: Path, base: Path) -> None:
    builds = base / "builds"
    builds.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".stage-", dir=builds) as temp:
        snapshot = Path(temp) / "snapshot"
        for name in (
            ".claude-plugin/marketplace.json",
            ".agents/plugins/marketplace.json",
        ):
            dest = snapshot / name
            dest.parent.mkdir(parents=True)
            shutil.copy2(source / name, dest)
        shutil.copytree(
            source / "plugin",
            snapshot / "plugin",
            symlinks=True,
            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", "*.pyc"),
        )
        digest = tree_hash(snapshot)
        version = builds / digest
        marker = ".build-marker"
        if version.exists():
            if (version / marker).read_text() != digest + "\n" or tree_hash(
                version
            ) != digest:
                raise ValueError(f"Incomplete plugin build: {version}")
        else:
            (snapshot / marker).write_text(digest + "\n")
            snapshot.rename(version)
        link = Path(temp) / "current"
        link.symlink_to(Path("builds") / digest)
        os.replace(link, base / "current")


if __name__ == "__main__":
    try:
        publish(Path(sys.argv[1]), Path(sys.argv[2]))
    except (OSError, ValueError) as error:
        sys.exit(f"install.sh: cannot publish the staged plugin: {error}")
