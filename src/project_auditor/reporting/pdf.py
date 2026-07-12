from __future__ import annotations

from playwright.sync_api import sync_playwright

from project_auditor.core.domain.models import Issue, ProjectProfile
from project_auditor.reporting.html import render_html


def render_pdf(profile: ProjectProfile, issues: tuple[Issue, ...]) -> bytes:
    """Renders the same HTML report through headless Chromium and prints it to PDF.

    Reuses the already-installed Playwright/Chromium dependency instead of
    adding a PDF library — no new install surface for a report format.
    """
    html = render_html(profile, issues)
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        page = browser.new_page()
        page.set_content(html, wait_until="load")
        pdf_bytes = page.pdf(format="A4", print_background=True)
        browser.close()
    return pdf_bytes
