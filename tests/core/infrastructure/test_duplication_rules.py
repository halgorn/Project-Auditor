from pathlib import Path

from project_auditor.core.infrastructure.duplication_rules import DuplicateFileRule, OrphanAssetRule


def test_duplicate_file_rule_flags_identical_content(tmp_path: Path) -> None:
    a = tmp_path / "a.py"
    b = tmp_path / "b.py"
    a.write_text("def foo():\n    return 1\n")
    b.write_text("def foo():\n    return 1\n")

    issues = DuplicateFileRule().analyze(tmp_path, [a, b])

    assert len(issues) == 1
    assert issues[0].rule == "duplicate-file"


def test_duplicate_file_rule_ignores_distinct_content(tmp_path: Path) -> None:
    a = tmp_path / "a.py"
    b = tmp_path / "b.py"
    a.write_text("x = 1\n")
    b.write_text("x = 2\n")
    assert DuplicateFileRule().analyze(tmp_path, [a, b]) == []


def test_orphan_asset_rule_flags_unreferenced_image(tmp_path: Path) -> None:
    image = tmp_path / "logo.png"
    image.write_bytes(b"fake-png-bytes")
    source = tmp_path / "app.py"
    source.write_text("x = 1\n")

    issues = OrphanAssetRule().analyze(tmp_path, [image, source])

    assert len(issues) == 1
    assert "logo.png" in issues[0].message


def test_orphan_asset_rule_ignores_referenced_image(tmp_path: Path) -> None:
    image = tmp_path / "logo.png"
    image.write_bytes(b"fake-png-bytes")
    source = tmp_path / "app.py"
    source.write_text('logo = "logo.png"\n')

    assert OrphanAssetRule().analyze(tmp_path, [image, source]) == []
