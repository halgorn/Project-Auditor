from __future__ import annotations

from html import escape

from project_auditor.core.domain.models import Issue, ProjectProfile, Severity
from project_auditor.reporting.dashboard import compute_health, overall_score

_SEVERITY_RANK = {Severity.HIGH: 0, Severity.MEDIUM: 1, Severity.LOW: 2}
_SEVERITY_COLOR = {Severity.HIGH: "#dc2626", Severity.MEDIUM: "#d97706", Severity.LOW: "#6b7280"}

_STYLE = """
body { font-family: -apple-system, BlinkMacSystemFont, sans-serif; max-width: 960px; margin: 2rem auto; padding: 0 1rem; color: #111; }
h1 { margin-bottom: 0.25rem; }
table { width: 100%; border-collapse: collapse; margin: 1rem 0; }
th, td { text-align: left; padding: 0.5rem; border-bottom: 1px solid #e5e7eb; }
th { background: #f9fafb; }
.badge { padding: 0.15rem 0.5rem; border-radius: 4px; color: white; font-size: 0.85em; }
"""


def render_html(profile: ProjectProfile, issues: tuple[Issue, ...]) -> str:
    stack_table = _stack_table(profile) if profile.detections else "<p><em>No known stack detected.</em></p>"
    issues_table = _issues_table(issues) if issues else "<p><em>No issues found.</em></p>"
    dashboard = _dashboard(issues)

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Project Audit Report</title>
<style>{_STYLE}</style>
</head>
<body>
<h1>Project Audit Report</h1>
<p><strong>Root:</strong> <code>{escape(str(profile.root))}</code></p>
<h2>Project Health</h2>
{dashboard}
<h2>Detected Stack</h2>
{stack_table}
<h2>Issues ({len(issues)})</h2>
{issues_table}
</body>
</html>
"""


def _dashboard(issues: tuple[Issue, ...]) -> str:
    scores = compute_health(issues)
    rows = "".join(f"<tr><td>{escape(category)}</td><td>{score:.0f}%</td></tr>" for category, score in scores.items())
    return (
        f"<p><strong>Overall: {overall_score(scores):.0f}%</strong></p>"
        f"<table><thead><tr><th>Category</th><th>Score</th></tr></thead><tbody>{rows}</tbody></table>"
    )


def _stack_table(profile: ProjectProfile) -> str:
    rows = "".join(
        f"<tr><td>{escape(d.name)}</td><td>{escape(d.category.value)}</td>"
        f"<td>{d.confidence:.0%}</td><td>{escape(', '.join(d.evidence))}</td></tr>"
        for d in sorted(profile.detections, key=lambda d: -d.confidence)
    )
    return (
        "<table><thead><tr><th>Stack</th><th>Category</th><th>Confidence</th><th>Evidence</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
    )


def _issues_table(issues: tuple[Issue, ...]) -> str:
    rows = "".join(
        f'<tr><td><span class="badge" style="background:{_SEVERITY_COLOR[i.severity]}">{i.severity.value}</span></td>'
        f"<td>{escape(i.rule)}</td><td>{escape(str(i.file))}</td><td>{i.line or ''}</td><td>{escape(i.message)}</td></tr>"
        for i in sorted(issues, key=lambda i: (_SEVERITY_RANK[i.severity], str(i.file), i.line or 0))
    )
    return (
        "<table><thead><tr><th>Severity</th><th>Rule</th><th>File</th><th>Line</th><th>Message</th></tr></thead>"
        f"<tbody>{rows}</tbody></table>"
    )
