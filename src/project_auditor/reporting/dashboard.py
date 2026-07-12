from __future__ import annotations

from project_auditor.core.domain.models import Issue, Severity

# ponytail: prefix-matched buckets, not a full taxonomy — enough to turn
# issue counts into the PRD's per-category percentages without a rule registry.
_CATEGORY_RULE_PREFIXES: dict[str, tuple[str, ...]] = {
    "Security": ("hardcoded-secrets",),
    "Consistency": ("todo-fixme", "unused-imports"),
    "Accessibility": ("axe:", "smart-explorer:accessibility"),
    "UI": ("smart-explorer:console-error", "smart-explorer:click-error", "visual-regression"),
    "Performance": ("runtime:",),
}
_SEVERITY_PENALTY = {Severity.HIGH: 15.0, Severity.MEDIUM: 7.0, Severity.LOW: 2.0}


def compute_health(issues: tuple[Issue, ...]) -> dict[str, float]:
    """Per-category health score (0-100), starting at 100 and docked per issue found."""
    scores = {category: 100.0 for category in _CATEGORY_RULE_PREFIXES}
    for issue in issues:
        for category, prefixes in _CATEGORY_RULE_PREFIXES.items():
            if any(issue.rule.startswith(prefix) for prefix in prefixes):
                scores[category] = max(0.0, scores[category] - _SEVERITY_PENALTY[issue.severity])
                break
    return scores


def overall_score(scores: dict[str, float]) -> float:
    return sum(scores.values()) / len(scores) if scores else 100.0
