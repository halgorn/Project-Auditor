from pathlib import Path

from project_auditor.core.domain.models import DetectionCategory, DetectionResult, Issue, ProjectProfile, Severity
from project_auditor.reporting.markdown import render_markdown


def test_render_markdown_includes_detections_and_issues() -> None:
    profile = ProjectProfile(
        root=Path("/tmp/proj"),
        detections=(DetectionResult("Python", DetectionCategory.LANGUAGE, 0.85, ("pyproject.toml",)),),
    )
    issues = (Issue(rule="todo-fixme", severity=Severity.LOW, message="TODO found", file=Path("app.py"), line=3),)

    output = render_markdown(profile, issues)

    assert "# Project Audit Report" in output
    assert "Python" in output
    assert "todo-fixme" in output
    assert "app.py" in output


def test_render_markdown_handles_empty_results() -> None:
    profile = ProjectProfile(root=Path("/tmp/proj"), detections=())
    output = render_markdown(profile, ())

    assert "No known stack detected" in output
    assert "No issues found" in output
