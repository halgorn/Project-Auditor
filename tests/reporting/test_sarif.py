import json
from pathlib import Path

from project_auditor.core.domain.models import Issue, ProjectProfile, Severity
from project_auditor.reporting.sarif import render_sarif


def test_render_sarif_produces_valid_json_with_expected_shape(tmp_path: Path) -> None:
    profile = ProjectProfile(root=tmp_path, detections=())
    issues = (
        Issue(rule="todo-fixme", severity=Severity.LOW, message="TODO found", file=Path("app.py"), line=3),
        Issue(rule="hardcoded-secrets", severity=Severity.HIGH, message="Possible secret", file=Path("cfg.py"), line=1),
    )

    output = json.loads(render_sarif(profile, issues))

    assert output["version"] == "2.1.0"
    run = output["runs"][0]
    assert run["tool"]["driver"]["name"] == "project-auditor"
    rule_ids = {r["id"] for r in run["tool"]["driver"]["rules"]}
    assert rule_ids == {"todo-fixme", "hardcoded-secrets"}
    assert len(run["results"]) == 2
    levels = {r["level"] for r in run["results"]}
    assert levels == {"note", "error"}


def test_render_sarif_handles_no_issues(tmp_path: Path) -> None:
    profile = ProjectProfile(root=tmp_path, detections=())
    output = json.loads(render_sarif(profile, ()))
    assert output["runs"][0]["results"] == []
