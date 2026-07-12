from __future__ import annotations

import json
from pathlib import Path

from project_auditor.core.application.file_walker import iter_project_files
from project_auditor.core.domain.models import DetectionCategory, DetectionResult
from project_auditor.core.domain.ports import FrameworkDetector


def _read_package_json(root: Path) -> dict | None:
    pkg_path = root / "package.json"
    if not pkg_path.is_file():
        return None
    try:
        return json.loads(pkg_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def _package_deps(pkg: dict) -> dict[str, str]:
    return {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}


class GitDetector(FrameworkDetector):
    name = "Git"
    category = DetectionCategory.VCS

    def detect(self, root: Path) -> DetectionResult | None:
        if (root / ".git").is_dir():
            return DetectionResult(self.name, self.category, 1.0, (".git",))
        return None


class DockerDetector(FrameworkDetector):
    name = "Docker"
    category = DetectionCategory.INFRA

    MARKERS = ("Dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml")

    def detect(self, root: Path) -> DetectionResult | None:
        evidence = tuple(m for m in self.MARKERS if (root / m).is_file())
        if evidence:
            return DetectionResult(self.name, self.category, 0.95, evidence)
        return None


class CicdDetector(FrameworkDetector):
    name = "CI/CD"
    category = DetectionCategory.INFRA

    def detect(self, root: Path) -> DetectionResult | None:
        evidence: list[str] = []
        workflows = root / ".github" / "workflows"
        if workflows.is_dir():
            evidence.extend(f".github/workflows/{f.name}" for f in workflows.glob("*.yml"))
            evidence.extend(f".github/workflows/{f.name}" for f in workflows.glob("*.yaml"))
        for marker in (".gitlab-ci.yml", "azure-pipelines.yml", ".circleci/config.yml"):
            if (root / marker).is_file():
                evidence.append(marker)
        if evidence:
            return DetectionResult(self.name, self.category, 0.9, tuple(evidence))
        return None


class NodeDetector(FrameworkDetector):
    name = "Node"
    category = DetectionCategory.LANGUAGE

    def detect(self, root: Path) -> DetectionResult | None:
        if (root / "package.json").is_file():
            return DetectionResult(self.name, self.category, 0.7, ("package.json",))
        return None


class ReactDetector(FrameworkDetector):
    name = "React"
    category = DetectionCategory.FRONTEND_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        pkg = _read_package_json(root)
        if pkg and "react" in _package_deps(pkg):
            return DetectionResult(self.name, self.category, 0.9, ("package.json:react",))
        return None


class AngularDetector(FrameworkDetector):
    name = "Angular"
    category = DetectionCategory.FRONTEND_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        evidence: list[str] = []
        if (root / "angular.json").is_file():
            evidence.append("angular.json")
        pkg = _read_package_json(root)
        if pkg and "@angular/core" in _package_deps(pkg):
            evidence.append("package.json:@angular/core")
        if evidence:
            return DetectionResult(self.name, self.category, 0.9, tuple(evidence))
        return None


class ElectronDetector(FrameworkDetector):
    name = "Electron"
    category = DetectionCategory.DESKTOP_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        pkg = _read_package_json(root)
        if pkg and "electron" in _package_deps(pkg):
            return DetectionResult(self.name, self.category, 0.9, ("package.json:electron",))
        return None


class PythonDetector(FrameworkDetector):
    name = "Python"
    category = DetectionCategory.LANGUAGE

    MARKERS = ("pyproject.toml", "requirements.txt", "setup.py", "Pipfile")

    def detect(self, root: Path) -> DetectionResult | None:
        evidence = [m for m in self.MARKERS if (root / m).is_file()]
        if not evidence and next(root.glob("*.py"), None) is not None:
            evidence.append("*.py")
        if evidence:
            return DetectionResult(self.name, self.category, 0.85, tuple(evidence))
        return None


class UnityDetector(FrameworkDetector):
    name = "Unity"
    category = DetectionCategory.GAME_ENGINE

    def detect(self, root: Path) -> DetectionResult | None:
        if (root / "Assets").is_dir() and (root / "ProjectSettings").is_dir():
            return DetectionResult(self.name, self.category, 0.95, ("Assets/", "ProjectSettings/"))
        return None


class QtDetector(FrameworkDetector):
    name = "Qt"
    category = DetectionCategory.DESKTOP_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        evidence = [f.name for f in root.glob("*.pro")]
        evidence.extend(f.name for f in root.glob("*.ui"))
        cmake = root / "CMakeLists.txt"
        if cmake.is_file() and "find_package(Qt" in cmake.read_text(encoding="utf-8", errors="ignore"):
            evidence.append("CMakeLists.txt:find_package(Qt)")
        if evidence:
            return DetectionResult(self.name, self.category, 0.85, tuple(evidence))
        return None


class AspNetDetector(FrameworkDetector):
    name = "ASP.NET"
    category = DetectionCategory.BACKEND_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        evidence = []
        for file in iter_project_files(root):
            if file.suffix != ".csproj":
                continue
            content = file.read_text(encoding="utf-8", errors="ignore")
            if "Microsoft.NET.Sdk.Web" in content or "AspNetCore" in content:
                evidence.append(str(file.relative_to(root)))
        if evidence:
            return DetectionResult(self.name, self.category, 0.9, tuple(evidence))
        return None


class FlutterDetector(FrameworkDetector):
    name = "Flutter"
    category = DetectionCategory.FRONTEND_FRAMEWORK

    def detect(self, root: Path) -> DetectionResult | None:
        pubspec = root / "pubspec.yaml"
        if pubspec.is_file() and "flutter:" in pubspec.read_text(encoding="utf-8", errors="ignore"):
            return DetectionResult(self.name, self.category, 0.9, ("pubspec.yaml",))
        return None


DEFAULT_DETECTORS: tuple[FrameworkDetector, ...] = (
    GitDetector(),
    DockerDetector(),
    CicdDetector(),
    NodeDetector(),
    ReactDetector(),
    AngularDetector(),
    ElectronDetector(),
    PythonDetector(),
    UnityDetector(),
    QtDetector(),
    AspNetDetector(),
    FlutterDetector(),
)
