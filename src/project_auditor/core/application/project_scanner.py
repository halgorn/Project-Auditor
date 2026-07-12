from __future__ import annotations

from pathlib import Path

from project_auditor.core.domain.models import ProjectProfile
from project_auditor.core.domain.ports import FrameworkDetector


class ProjectScanner:
    """Use case: detects which technology stacks are present in a project.

    Detectors are injected rather than hardcoded so the set of recognized
    stacks can grow (or be swapped in tests) without changing this class.
    """

    def __init__(self, detectors: tuple[FrameworkDetector, ...]) -> None:
        self._detectors = detectors

    def scan(self, root: Path) -> ProjectProfile:
        if not root.is_dir():
            raise NotADirectoryError(f"{root} is not a directory")

        detections = tuple(
            result
            for detector in self._detectors
            if (result := detector.detect(root)) is not None
        )
        return ProjectProfile(root=root, detections=detections)
