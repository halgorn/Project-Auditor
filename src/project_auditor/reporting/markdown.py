from __future__ import annotations

from project_auditor.core.domain.models import Issue, ProjectProfile, Severity
from project_auditor.reporting.dashboard import compute_health, overall_score

_SEVERITY_RANK = {Severity.HIGH: 0, Severity.MEDIUM: 1, Severity.LOW: 2}


def render_markdown(profile: ProjectProfile, issues: tuple[Issue, ...]) -> str:
    scores = compute_health(issues)
    lines = ["# Project Audit Report", "", f"**Root:** `{profile.root}`", "", "## Project Health", ""]
    lines.append(f"**Overall: {overall_score(scores):.0f}%**")
    lines.append("")
    lines.append("| Category | Score |")
    lines.append("|---|---|")
    for category, score in scores.items():
        lines.append(f"| {category} | {score:.0f}% |")
    lines += ["", "## Detected Stack", ""]

    if profile.detections:
        lines.append("| Stack | Category | Confidence | Evidence |")
        lines.append("|---|---|---|---|")
        for d in sorted(profile.detections, key=lambda d: -d.confidence):
            lines.append(f"| {d.name} | {d.category.value} | {d.confidence:.0%} | {', '.join(d.evidence)} |")
    else:
        lines.append("_No known stack detected._")

    lines += ["", f"## Issues ({len(issues)})", ""]

    if issues:
        lines.append("| Severity | Rule | File | Line | Message |")
        lines.append("|---|---|---|---|---|")
        for issue in sorted(issues, key=lambda i: (_SEVERITY_RANK[i.severity], str(i.file), i.line or 0)):
            lines.append(
                f"| {issue.severity.value} | {issue.rule} | {issue.file} | {issue.line or ''} | {issue.message} |"
            )
    else:
        lines.append("_No issues found._")

    return "\n".join(lines) + "\n"
