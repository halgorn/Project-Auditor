from __future__ import annotations

from collections import defaultdict

from project_auditor.core.domain.models import Issue, Severity
from project_auditor.core.infrastructure.smart_explorer import ExplorationResult


class ConsistencyEngine:
    """Compares button behavior across explored pages and flags inconsistencies.

    ponytail: heuristic pattern-matching (disabled/spinner state per label),
    not a learned/semantic model — this is what the PRD's "AI Consistency
    Engine" reduces to without an LLM provider. Swap in an LLM-based
    comparison later if the heuristic proves too coarse; add when a model
    provider is chosen.
    """

    def check(self, results: tuple[ExplorationResult, ...]) -> tuple[Issue, ...]:
        occurrences_by_label: dict[str, list[tuple[str, bool, bool]]] = defaultdict(list)
        for result in results:
            for sig in result.button_signatures:
                occurrences_by_label[sig.label].append((result.url, sig.disabled_after_click, sig.spinner_shown))

        issues: list[Issue] = []
        for label, occurrences in occurrences_by_label.items():
            if len(occurrences) < 2:
                continue
            distinct_behaviors = {(disabled, spinner) for _, disabled, spinner in occurrences}
            if len(distinct_behaviors) > 1:
                urls = ", ".join(url for url, _, _ in occurrences)
                issues.append(
                    Issue(
                        rule="consistency:behavior-mismatch",
                        severity=Severity.MEDIUM,
                        message=(
                            f'Button "{label}" behaves inconsistently across pages: '
                            f"disable/spinner state differs ({urls})"
                        ),
                        file=urls,
                    )
                )
        return tuple(issues)
