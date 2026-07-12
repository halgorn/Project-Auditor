from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from pathlib import Path


class DetectionCategory(str, Enum):
    LANGUAGE = "language"
    FRONTEND_FRAMEWORK = "frontend_framework"
    BACKEND_FRAMEWORK = "backend_framework"
    DESKTOP_FRAMEWORK = "desktop_framework"
    GAME_ENGINE = "game_engine"
    INFRA = "infra"
    VCS = "vcs"


@dataclass(frozen=True)
class DetectionResult:
    """A single technology stack detected in a project, with the evidence for it."""

    name: str
    category: DetectionCategory
    confidence: float
    evidence: tuple[str, ...]


@dataclass(frozen=True)
class ProjectProfile:
    """The full set of technology stacks detected for a scanned project."""

    root: Path
    detections: tuple[DetectionResult, ...]

    def has(self, name: str) -> bool:
        return any(d.name == name for d in self.detections)


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


@dataclass(frozen=True)
class Issue:
    """A single static analysis finding."""

    rule: str
    severity: Severity
    message: str
    file: Path | str
    line: int | None = None
