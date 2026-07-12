import json
from pathlib import Path

import pytest

from project_auditor.core.application.project_scanner import ProjectScanner
from project_auditor.core.infrastructure.detectors import DEFAULT_DETECTORS


def test_scan_detects_multiple_stacks(tmp_path: Path) -> None:
    (tmp_path / ".git").mkdir()
    (tmp_path / "package.json").write_text(json.dumps({"dependencies": {"react": "^18.0.0"}}))

    profile = ProjectScanner(DEFAULT_DETECTORS).scan(tmp_path)

    assert profile.has("Git")
    assert profile.has("Node")
    assert profile.has("React")
    assert not profile.has("Unity")


def test_scan_empty_project_returns_no_detections(tmp_path: Path) -> None:
    profile = ProjectScanner(DEFAULT_DETECTORS).scan(tmp_path)
    assert profile.detections == ()


def test_scan_raises_for_missing_directory(tmp_path: Path) -> None:
    missing = tmp_path / "does-not-exist"
    with pytest.raises(NotADirectoryError):
        ProjectScanner(DEFAULT_DETECTORS).scan(missing)
