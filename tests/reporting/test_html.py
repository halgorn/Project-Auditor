from pathlib import Path

from project_auditor.core.domain.models import DetectionCategory, DetectionResult, Issue, ProjectProfile, Severity
from project_auditor.reporting.html import render_html


def test_render_html_includes_detections_and_issues() -> None:
    profile = ProjectProfile(
        root=Path("/tmp/proj"),
        detections=(DetectionResult("Python", DetectionCategory.LANGUAGE, 0.85, ("pyproject.toml",)),),
    )
    issues = (Issue(rule="todo-fixme", severity=Severity.LOW, message="TODO found", file=Path("app.py"), line=3),)

    output = render_html(profile, issues)

    assert "<!doctype html>" in output
    assert "Python" in output
    assert "todo-fixme" in output
    assert "app.py" in output


def test_render_html_escapes_untrusted_content() -> None:
    profile = ProjectProfile(root=Path("/tmp/proj"), detections=())
    issues = (
        Issue(rule="todo-fixme", severity=Severity.LOW, message="<script>alert(1)</script>", file=Path("x.py")),
    )

    output = render_html(profile, issues)

    assert "<script>alert(1)</script>" not in output
    assert "&lt;script&gt;" in output


def test_render_html_handles_empty_results() -> None:
    profile = ProjectProfile(root=Path("/tmp/proj"), detections=())
    output = render_html(profile, ())

    assert "No known stack detected" in output
    assert "No issues found" in output
