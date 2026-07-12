from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from axe_playwright_python.sync_playwright import Axe
from playwright.sync_api import Error as PlaywrightError
from playwright.sync_api import sync_playwright

from project_auditor.core.domain.models import Issue, Severity

# ponytail: buttons/links that trigger navigation are out of scope for v1 —
# clicking them would leave the page and break the rest of the exploration.
# Menu/screen navigation is a separate future capability.
CLICKABLE_SELECTOR = "button, [role=button], input[type=submit], input[type=button]"

_AXE_IMPACT_SEVERITY = {
    "critical": Severity.HIGH,
    "serious": Severity.HIGH,
    "moderate": Severity.MEDIUM,
    "minor": Severity.LOW,
}


@dataclass(frozen=True)
class ExplorationResult:
    url: str
    buttons_found: int
    issues: tuple[Issue, ...]
    screenshot: Path | None


class SmartExplorer:
    """Launches a running web app with Playwright and clicks every button it
    can find, reporting console errors, click failures, and missing
    accessible names.
    """

    def __init__(self, timeout_ms: int = 5000) -> None:
        self._timeout_ms = timeout_ms

    def explore(self, url: str, screenshot_dir: Path | None = None) -> ExplorationResult:
        issues: list[Issue] = []

        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()
            page.on("dialog", lambda dialog: dialog.dismiss())

            console_errors: list[str] = []
            page.on("console", lambda msg: console_errors.append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda exc: console_errors.append(str(exc)))

            page.goto(url, timeout=self._timeout_ms, wait_until="load")
            issues.extend(self._drain_console_errors(console_errors, url, "on load"))
            issues.extend(self._run_accessibility_scan(page, url))

            buttons_found = len(page.query_selector_all(CLICKABLE_SELECTOR))

            for index in range(buttons_found):
                handles = page.query_selector_all(CLICKABLE_SELECTOR)
                if index >= len(handles):
                    break
                handle = handles[index]

                issues.extend(self._check_accessible_name(handle, url, index))

                console_errors.clear()
                try:
                    if handle.is_visible() and handle.is_enabled():
                        handle.click(timeout=self._timeout_ms)
                        page.wait_for_timeout(200)
                except PlaywrightError as exc:
                    issues.append(
                        Issue(
                            rule="smart-explorer:click-error",
                            severity=Severity.MEDIUM,
                            message=f"Element #{index} failed to click: {exc}",
                            file=url,
                        )
                    )
                issues.extend(self._drain_console_errors(console_errors, url, f"after clicking element #{index}"))

            screenshot_path = self._save_screenshot(page, screenshot_dir)
            browser.close()

        return ExplorationResult(url=url, buttons_found=buttons_found, issues=tuple(issues), screenshot=screenshot_path)

    @staticmethod
    def _drain_console_errors(console_errors: list[str], url: str, when: str) -> list[Issue]:
        issues = [
            Issue(
                rule="smart-explorer:console-error",
                severity=Severity.HIGH,
                message=f"Console error {when}: {text}",
                file=url,
            )
            for text in console_errors
        ]
        console_errors.clear()
        return issues

    @staticmethod
    def _run_accessibility_scan(page, url: str) -> list[Issue]:
        results = Axe().run(page)
        issues = []
        for violation in results.response.get("violations", []):
            severity = _AXE_IMPACT_SEVERITY.get(violation.get("impact"), Severity.MEDIUM)
            node_count = len(violation.get("nodes", []))
            issues.append(
                Issue(
                    rule=f"axe:{violation['id']}",
                    severity=severity,
                    message=f"{violation['help']} ({node_count} element(s))",
                    file=url,
                )
            )
        return issues

    @staticmethod
    def _check_accessible_name(handle, url: str, index: int) -> list[Issue]:
        accessible_name = handle.evaluate("el => (el.getAttribute('aria-label') || el.textContent || '').trim()")
        if accessible_name:
            return []
        return [
            Issue(
                rule="smart-explorer:accessibility",
                severity=Severity.MEDIUM,
                message=f"Element #{index} has no accessible name (no text or aria-label)",
                file=url,
            )
        ]

    @staticmethod
    def _save_screenshot(page, screenshot_dir: Path | None) -> Path | None:
        if screenshot_dir is None:
            return None
        screenshot_dir.mkdir(parents=True, exist_ok=True)
        screenshot_path = screenshot_dir / "explored.png"
        page.screenshot(path=str(screenshot_path), full_page=True)
        return screenshot_path
