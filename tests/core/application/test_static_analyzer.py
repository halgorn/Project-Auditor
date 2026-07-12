from pathlib import Path

from project_auditor.core.application.static_analyzer import StaticAnalyzer
from project_auditor.core.infrastructure.rules import DEFAULT_RULES


def test_analyze_finds_issues_across_rules(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("import os\n# TODO: cleanup\nx = 1\n")

    issues = StaticAnalyzer(DEFAULT_RULES).analyze(tmp_path)

    rules_triggered = {i.rule for i in issues}
    assert "unused-imports" in rules_triggered
    assert "todo-fixme" in rules_triggered


def test_analyze_ignores_node_modules_and_git(tmp_path: Path) -> None:
    ignored = tmp_path / "node_modules" / "pkg"
    ignored.mkdir(parents=True)
    (ignored / "index.py").write_text("import os\n")
    (tmp_path / ".git").mkdir()
    (tmp_path / ".git" / "config").write_text("# TODO: nope\n")

    issues = StaticAnalyzer(DEFAULT_RULES).analyze(tmp_path)

    assert issues == ()
