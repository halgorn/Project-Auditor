from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageChops

from project_auditor.core.domain.models import Issue, Severity


class VisualRegressionChecker:
    """Compares two screenshots and reports an Issue when they diverge."""

    def __init__(self, threshold: float = 0.01) -> None:
        # ponytail: fraction of changed pixels that trips an issue; raise/lower per project noise tolerance
        self._threshold = threshold

    def compare(self, baseline: Path, current: Path, diff_output: Path | None = None) -> Issue | None:
        base_img = Image.open(baseline).convert("RGB")
        curr_img = Image.open(current).convert("RGB")

        if base_img.size != curr_img.size:
            return Issue(
                rule="visual-regression",
                severity=Severity.HIGH,
                message=f"Screenshot dimensions changed: {base_img.size} -> {curr_img.size}",
                file=str(current),
            )

        diff = ImageChops.difference(base_img, curr_img).convert("L")
        total_pixels = base_img.size[0] * base_img.size[1]
        unchanged_pixels = diff.histogram()[0]
        changed_ratio = (total_pixels - unchanged_pixels) / total_pixels

        if changed_ratio <= self._threshold:
            return None

        if diff_output is not None:
            diff_output.parent.mkdir(parents=True, exist_ok=True)
            diff.save(diff_output)

        severity = Severity.HIGH if changed_ratio > 0.05 else Severity.MEDIUM
        return Issue(
            rule="visual-regression",
            severity=severity,
            message=f"Screenshot changed by {changed_ratio:.1%} of pixels",
            file=str(current),
        )
