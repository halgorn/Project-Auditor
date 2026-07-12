from pathlib import Path

from PIL import Image

from project_auditor.core.infrastructure.visual_diff import VisualRegressionChecker


def _save_solid_image(path: Path, size: tuple[int, int], color: tuple[int, int, int]) -> None:
    Image.new("RGB", size, color).save(path)


def test_compare_returns_none_for_identical_images(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.png"
    current = tmp_path / "current.png"
    _save_solid_image(baseline, (100, 100), (255, 255, 255))
    _save_solid_image(current, (100, 100), (255, 255, 255))

    assert VisualRegressionChecker().compare(baseline, current) is None


def test_compare_flags_significant_pixel_changes(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.png"
    current = tmp_path / "current.png"
    _save_solid_image(baseline, (100, 100), (255, 255, 255))
    _save_solid_image(current, (100, 100), (0, 0, 0))

    issue = VisualRegressionChecker().compare(baseline, current)

    assert issue is not None
    assert issue.rule == "visual-regression"
    assert "100.0%" in issue.message


def test_compare_flags_dimension_change(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.png"
    current = tmp_path / "current.png"
    _save_solid_image(baseline, (100, 100), (255, 255, 255))
    _save_solid_image(current, (200, 100), (255, 255, 255))

    issue = VisualRegressionChecker().compare(baseline, current)

    assert issue is not None
    assert "dimensions changed" in issue.message


def test_compare_ignores_changes_below_threshold(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.png"
    current = tmp_path / "current.png"
    img = Image.new("RGB", (100, 100), (255, 255, 255))
    img.save(baseline)
    # change a single pixel out of 10,000 (0.01%), well under the 1% default threshold
    img.putpixel((0, 0), (0, 0, 0))
    img.save(current)

    assert VisualRegressionChecker().compare(baseline, current) is None


def test_compare_writes_diff_image_when_requested(tmp_path: Path) -> None:
    baseline = tmp_path / "baseline.png"
    current = tmp_path / "current.png"
    diff_output = tmp_path / "diff.png"
    _save_solid_image(baseline, (100, 100), (255, 255, 255))
    _save_solid_image(current, (100, 100), (0, 0, 0))

    VisualRegressionChecker().compare(baseline, current, diff_output=diff_output)

    assert diff_output.exists()
