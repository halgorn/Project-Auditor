from pathlib import Path

from project_auditor.core.infrastructure.rules import SecretsRule, TodoFixmeRule, UnusedImportsRule


def test_todo_fixme_rule_reports_marker_with_detail(tmp_path: Path) -> None:
    file = tmp_path / "note.py"
    file.write_text("# TODO: refactor this\nx = 1\n")

    issues = TodoFixmeRule().analyze(tmp_path, [file])

    assert len(issues) == 1
    assert issues[0].line == 1
    assert "refactor this" in issues[0].message


def test_todo_fixme_rule_ignores_clean_files(tmp_path: Path) -> None:
    file = tmp_path / "clean.py"
    file.write_text("x = 1\n")
    assert TodoFixmeRule().analyze(tmp_path, [file]) == []


def test_secrets_rule_detects_aws_key(tmp_path: Path) -> None:
    file = tmp_path / "config.py"
    file.write_text('AWS_KEY = "AKIAABCDEFGHIJKLMNOP"\n')

    issues = SecretsRule().analyze(tmp_path, [file])

    assert len(issues) == 1
    assert issues[0].rule == "hardcoded-secrets"


def test_secrets_rule_detects_hardcoded_password_assignment(tmp_path: Path) -> None:
    file = tmp_path / "config.py"
    file.write_text('password = "supersecret123"\n')

    issues = SecretsRule().analyze(tmp_path, [file])

    assert len(issues) == 1


def test_secrets_rule_ignores_short_values(tmp_path: Path) -> None:
    file = tmp_path / "config.py"
    file.write_text('password = "abc"\n')
    assert SecretsRule().analyze(tmp_path, [file]) == []


def test_unused_imports_rule_flags_unreferenced_import(tmp_path: Path) -> None:
    file = tmp_path / "mod.py"
    file.write_text("import os\nimport sys\n\nprint(sys.path)\n")

    issues = UnusedImportsRule().analyze(tmp_path, [file])

    assert len(issues) == 1
    assert "os" in issues[0].message


def test_unused_imports_rule_ignores_used_imports(tmp_path: Path) -> None:
    file = tmp_path / "mod.py"
    file.write_text("import os\nprint(os.getcwd())\n")
    assert UnusedImportsRule().analyze(tmp_path, [file]) == []


def test_unused_imports_rule_ignores_dunder_all_exports(tmp_path: Path) -> None:
    file = tmp_path / "mod.py"
    file.write_text("from foo import bar\n\n__all__ = ['bar']\n")
    assert UnusedImportsRule().analyze(tmp_path, [file]) == []


def test_unused_imports_rule_ignores_explicit_reexport(tmp_path: Path) -> None:
    file = tmp_path / "mod.py"
    file.write_text("from foo import bar as bar\n")
    assert UnusedImportsRule().analyze(tmp_path, [file]) == []


def test_unused_imports_rule_skips_non_python_files(tmp_path: Path) -> None:
    file = tmp_path / "notes.txt"
    file.write_text("import os\n")
    assert UnusedImportsRule().analyze(tmp_path, [file]) == []
