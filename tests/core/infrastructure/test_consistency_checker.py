from project_auditor.core.infrastructure.consistency_checker import ConsistencyEngine
from project_auditor.core.infrastructure.smart_explorer import ButtonSignature, ExplorationResult


def _result(url: str, *signatures: ButtonSignature) -> ExplorationResult:
    return ExplorationResult(url=url, buttons_found=len(signatures), issues=(), screenshot=None, button_signatures=signatures)


def test_flags_same_label_with_different_behavior_across_pages() -> None:
    page_a = _result("http://a", ButtonSignature(label="Scan", disabled_after_click=True, spinner_shown=True))
    page_b = _result("http://b", ButtonSignature(label="Scan", disabled_after_click=False, spinner_shown=False))

    issues = ConsistencyEngine().check((page_a, page_b))

    assert len(issues) == 1
    assert issues[0].rule == "consistency:behavior-mismatch"
    assert "Scan" in issues[0].message


def test_no_issue_when_behavior_matches_across_pages() -> None:
    sig = ButtonSignature(label="Scan", disabled_after_click=True, spinner_shown=True)
    page_a = _result("http://a", sig)
    page_b = _result("http://b", sig)

    issues = ConsistencyEngine().check((page_a, page_b))

    assert issues == ()


def test_no_issue_for_a_single_occurrence() -> None:
    page_a = _result("http://a", ButtonSignature(label="Scan", disabled_after_click=True, spinner_shown=True))

    issues = ConsistencyEngine().check((page_a,))

    assert issues == ()
