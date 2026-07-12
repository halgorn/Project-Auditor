from __future__ import annotations

import ast
import re
from pathlib import Path

from project_auditor.core.domain.models import Issue, Severity
from project_auditor.core.domain.ports import AnalysisRule

# ponytail: skip huge files during text scans, raise if real projects need bigger assets scanned
_MAX_SCAN_SIZE = 1_000_000

_TODO_FIXME = re.compile(r"\b(TODO|FIXME)\b[:\s]*(.*)")

_SECRET_PATTERNS = (
    ("aws-access-key-id", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("private-key-block", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA |)PRIVATE KEY-----")),
    (
        "hardcoded-secret-assignment",
        re.compile(r'(?i)\b(api[_-]?key|secret|password|passwd|access[_-]?token)\b\s*[:=]\s*["\'][^"\']{8,}["\']'),
    ),
)


def _read_text(file: Path) -> str | None:
    try:
        if file.stat().st_size > _MAX_SCAN_SIZE:
            return None
        return file.read_text(encoding="utf-8")
    except (UnicodeDecodeError, OSError):
        return None


class TodoFixmeRule(AnalysisRule):
    name = "todo-fixme"

    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        issues: list[Issue] = []
        for file in files:
            text = _read_text(file)
            if text is None:
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                match = _TODO_FIXME.search(line)
                if not match:
                    continue
                marker, detail = match.group(1), match.group(2).strip()
                message = f"{marker} found" + (f": {detail}" if detail else "")
                issues.append(
                    Issue(
                        rule=self.name,
                        severity=Severity.LOW,
                        message=message,
                        file=file.relative_to(root),
                        line=lineno,
                    )
                )
        return issues


class SecretsRule(AnalysisRule):
    name = "hardcoded-secrets"

    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        issues: list[Issue] = []
        for file in files:
            text = _read_text(file)
            if text is None:
                continue
            for lineno, line in enumerate(text.splitlines(), start=1):
                for pattern_name, pattern in _SECRET_PATTERNS:
                    if pattern.search(line):
                        issues.append(
                            Issue(
                                rule=self.name,
                                severity=Severity.HIGH,
                                message=f"Possible hardcoded secret ({pattern_name})",
                                file=file.relative_to(root),
                                line=lineno,
                            )
                        )
        return issues


class UnusedImportsRule(AnalysisRule):
    """Flags Python imports whose bound name is never referenced in the file."""

    name = "unused-imports"

    def analyze(self, root: Path, files: list[Path]) -> list[Issue]:
        issues: list[Issue] = []
        for file in files:
            if file.suffix != ".py":
                continue
            text = _read_text(file)
            if text is None:
                continue
            try:
                tree = ast.parse(text, filename=str(file))
            except SyntaxError:
                continue

            imported = self._imported_names(tree)
            used = {node.id for node in ast.walk(tree) if isinstance(node, ast.Name)}
            exported = self._dunder_all_names(tree)

            for bound_name, lineno in imported.items():
                if bound_name in used or bound_name in exported:
                    continue
                issues.append(
                    Issue(
                        rule=self.name,
                        severity=Severity.LOW,
                        message=f"Unused import '{bound_name}'",
                        file=file.relative_to(root),
                        line=lineno,
                    )
                )
        return issues

    @staticmethod
    def _imported_names(tree: ast.Module) -> dict[str, int]:
        imported: dict[str, int] = {}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.asname and alias.asname == alias.name:
                        continue  # import x as x: explicit re-export convention
                    bound = alias.asname or alias.name.split(".")[0]
                    imported[bound] = node.lineno
            elif isinstance(node, ast.ImportFrom):
                if node.module == "__future__":
                    continue
                for alias in node.names:
                    if alias.name == "*" or (alias.asname and alias.asname == alias.name):
                        continue
                    bound = alias.asname or alias.name
                    imported[bound] = node.lineno
        return imported

    @staticmethod
    def _dunder_all_names(tree: ast.Module) -> set[str]:
        names: set[str] = set()
        for node in ast.walk(tree):
            if not isinstance(node, ast.Assign):
                continue
            if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                continue
            if node.targets[0].id != "__all__" or not isinstance(node.value, (ast.List, ast.Tuple, ast.Set)):
                continue
            for elt in node.value.elts:
                if isinstance(elt, ast.Constant) and isinstance(elt.value, str):
                    names.add(elt.value)
        return names


DEFAULT_RULES: tuple[AnalysisRule, ...] = (
    TodoFixmeRule(),
    SecretsRule(),
    UnusedImportsRule(),
)
