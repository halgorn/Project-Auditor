from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from project_auditor.core.domain.models import DetectionCategory, DetectionResult, Issue


class FrameworkDetector(ABC):
    """Port: detects whether a given technology stack is present in a project.

    Concrete detectors live in the infrastructure layer so new stacks (or
    audit packs) can be added without changing the scanner that consumes them.
    """

    name: str
    category: DetectionCategory

    @abstractmethod
    def detect(self, root: Path) -> DetectionResult | None:
        """Return a DetectionResult if this stack is present at root, else None."""


class AnalysisRule(ABC):
    """Port: inspects a project's files and reports findings.

    Concrete rules live in the infrastructure layer so new checks (or audit
    packs) can be added without changing the analyzer that runs them.
    """

    name: str

    @abstractmethod
    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        """Return the Issues found among files (all under root)."""
