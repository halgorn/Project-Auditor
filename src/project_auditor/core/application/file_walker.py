from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    "node_modules",
    "__pycache__",
    ".venv",
    "venv",
    "dist",
    "build",
    ".pytest_cache",
    ".mypy_cache",
    ".tokensave",
    ".serena",
    ".claude",
    # Unity
    "Library",
    "Temp",
    "Logs",
    "UserSettings",
    "Build",
    "Builds",
    # .NET / IDE
    "obj",
    "bin",
    ".vs",
    ".idea",
}


def iter_project_files(root: Path) -> Iterator[Path]:
    """Yield every file under root, pruning build artifact and dependency dirs
    from the walk itself so they're never descended into (not just filtered)."""
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_DIRS and not d.endswith(".egg-info")]
        for filename in filenames:
            yield Path(dirpath) / filename
