from project_auditor.core.domain.models import Issue, Severity
from project_auditor.reporting.dashboard import compute_health, overall_score


def test_no_issues_gives_perfect_score():
    scores = compute_health(())
    assert all(score == 100.0 for score in scores.values())
    assert overall_score(scores) == 100.0


def test_secret_issue_docks_only_security():
    issue = Issue(rule="hardcoded-secrets", severity=Severity.HIGH, message="msg", file="f.py")
    scores = compute_health((issue,))
    assert scores["Security"] == 85.0
    assert scores["Accessibility"] == 100.0


def test_score_never_goes_below_zero():
    issues = tuple(
        Issue(rule="hardcoded-secrets", severity=Severity.HIGH, message="msg", file="f.py") for _ in range(10)
    )
    scores = compute_health(issues)
    assert scores["Security"] == 0.0
