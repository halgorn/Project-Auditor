from pathlib import Path
from urllib.parse import quote

from project_auditor.core.infrastructure.smart_explorer import SmartExplorer


def _data_url(html: str) -> str:
    return "data:text/html," + quote(html)


def test_explore_counts_buttons_and_flags_missing_accessible_name() -> None:
    html = "<html><body><button>Save</button><button></button></body></html>"

    result = SmartExplorer().explore(_data_url(html))

    assert result.buttons_found == 2
    accessibility_issues = [i for i in result.issues if i.rule == "smart-explorer:accessibility"]
    assert len(accessibility_issues) == 1


def test_explore_captures_console_error_triggered_by_click() -> None:
    html = '<html><body><button onclick="thisFunctionDoesNotExist()">Boom</button></body></html>'

    result = SmartExplorer().explore(_data_url(html))

    console_issues = [i for i in result.issues if i.rule == "smart-explorer:console-error"]
    assert len(console_issues) == 1


def test_explore_runs_axe_accessibility_scan() -> None:
    html = "<html><body><button>Save</button></body></html>"

    result = SmartExplorer().explore(_data_url(html))

    axe_issues = [i for i in result.issues if i.rule.startswith("axe:")]
    assert any(i.rule == "axe:html-has-lang" for i in axe_issues)


def test_explore_saves_full_page_screenshot(tmp_path: Path) -> None:
    html = "<html><body><button>Hi</button></body></html>"

    result = SmartExplorer().explore(_data_url(html), screenshot_dir=tmp_path)

    assert result.screenshot is not None
    assert result.screenshot.exists()

def test_explore_captures_button_signature_with_label() -> None:
    html = "<html><body><button>Save</button></body></html>"

    result = SmartExplorer().explore(_data_url(html))

    assert len(result.button_signatures) == 1
    assert result.button_signatures[0].label == "Save"
