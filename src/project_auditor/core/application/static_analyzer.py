from __future__ import annotations

from pathlib import Path

from project_auditor.core.application.file_walker import iter_project_files
from project_auditor.core.domain.models import Issue
from project_auditor.core.domain.ports import AnalysisRule


class StaticAnalyzer:
    """Use case: runs static analysis rules over a project's files."""

    def __init__(self, rules: tuple[AnalysisRule, ...]) -> None:
        self._rules = rules

    def analyze(self, root: Path) -> tuple[Issue, ...]:
        if not root.is_dir():
            raise NotADirectoryError(f"{root} is not a directory")

        files = list(iter_project_files(root))
        issues: list[Issue] = []
        for rule in self._rules:
            issues.extend(rule.analyze(root, files))
        return tuple(issues)
