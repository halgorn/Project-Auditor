from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.table import Table

from project_auditor.core.application.project_scanner import ProjectScanner
from project_auditor.core.application.static_analyzer import StaticAnalyzer
from project_auditor.core.domain.models import Issue, ProjectProfile, Severity
from project_auditor.core.infrastructure.consistency_checker import ConsistencyEngine
from project_auditor.core.infrastructure.desktop_explorer import DesktopExplorer
from project_auditor.core.infrastructure.detectors import DEFAULT_DETECTORS
from project_auditor.core.infrastructure.duplication_rules import DEFAULT_DUPLICATION_RULES
from project_auditor.core.infrastructure.rules import DEFAULT_RULES
from project_auditor.core.infrastructure.runtime_monitor import RuntimeMonitor
from project_auditor.core.infrastructure.smart_explorer import ExplorationResult, SmartExplorer
from project_auditor.core.infrastructure.visual_diff import VisualRegressionChecker
from project_auditor.reporting.dashboard import compute_health, overall_score
from project_auditor.reporting.html import render_html
from project_auditor.reporting.markdown import render_markdown
from project_auditor.reporting.pdf import render_pdf
from project_auditor.reporting.sarif import render_sarif

app = typer.Typer(help="Project Auditor — Your AI Quality Engineer.")
console = Console()

_STATIC_ANALYSIS_RULES = DEFAULT_RULES + DEFAULT_DUPLICATION_RULES

_SEVERITY_STYLE = {Severity.HIGH: "bold red", Severity.MEDIUM: "yellow", Severity.LOW: "dim"}
_SEVERITY_RANK = {Severity.HIGH: 0, Severity.MEDIUM: 1, Severity.LOW: 2}


@app.command()
def scan(
    path: Path = typer.Argument(Path("."), help="Path to the project to scan"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of tables"),
    report: Path | None = typer.Option(
        None, "--report", help="Write an audit report to this path (.md, .html, .sarif, or .pdf)"
    ),
) -> None:
    """Detect the project's stack and run static analysis on it."""
    root = path.resolve()
    profile = ProjectScanner(DEFAULT_DETECTORS).scan(root)
    issues = StaticAnalyzer(_STATIC_ANALYSIS_RULES).analyze(root)

    if report is not None:
        if report.suffix == ".pdf":
            report.write_bytes(render_pdf(profile, issues))
        else:
            renderers = {".html": render_html, ".sarif": render_sarif}
            render = renderers.get(report.suffix, render_markdown)
            report.write_text(render(profile, issues), encoding="utf-8")
        console.print(f"[green]Report written to {report}[/green]")

    if as_json:
        console.print_json(data=_scan_to_dict(profile, issues))
        return

    _print_dashboard(issues)
    _print_stack_table(profile)
    _print_issues_table(issues)


@app.command()
def dashboard(
    path: Path = typer.Argument(Path("."), help="Path to the project to score"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of a table"),
) -> None:
    """Print the project's health score by category (Security, Accessibility, UI, ...)."""
    root = path.resolve()
    issues = StaticAnalyzer(_STATIC_ANALYSIS_RULES).analyze(root)
    scores = compute_health(issues)

    if as_json:
        console.print_json(data={"overall": overall_score(scores), "categories": scores})
        return

    _print_dashboard(issues)


@app.command()
def consistency(
    urls: list[str] = typer.Argument(..., help="Two or more URLs of pages to explore and compare"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of a table"),
) -> None:
    """Explore multiple pages and flag buttons that behave inconsistently across them (AI Consistency Engine)."""
    explorer = SmartExplorer()
    results = tuple(explorer.explore(url) for url in urls)
    issues = ConsistencyEngine().check(results)

    if as_json:
        console.print_json(data=_issues_to_list(issues))
        return

    console.print(f"[bold]Compared {len(urls)} page(s)[/bold]")
    _print_issues_table(issues)


@app.command()
def monitor(
    pid: int = typer.Argument(..., help="Process ID of the running application to monitor"),
    duration: float = typer.Option(10.0, help="How long to sample, in seconds"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of a table"),
) -> None:
    """Sample CPU/RAM/threads of a running process and flag leaks, crashes, or sustained high CPU (Runtime Analysis)."""
    report = RuntimeMonitor().monitor(pid, duration_s=duration)

    if as_json:
        console.print_json(
            data={
                "pid": report.pid,
                "samples": [
                    {
                        "elapsed_s": s.elapsed_s,
                        "cpu_percent": s.cpu_percent,
                        "rss_mb": s.rss_mb,
                        "threads": s.threads,
                    }
                    for s in report.samples
                ],
                "issues": _issues_to_list(report.issues),
            }
        )
        return

    console.print(f"[bold]Monitored pid {report.pid}[/bold] — {len(report.samples)} sample(s)")
    if report.samples:
        avg_cpu = sum(s.cpu_percent for s in report.samples) / len(report.samples)
        peak_rss = max(s.rss_mb for s in report.samples)
        console.print(f"Average CPU: {avg_cpu:.1f}%  Peak RSS: {peak_rss:.1f}MB")
    _print_issues_table(report.issues)


@app.command()
def explore(
    target: str = typer.Argument(..., help="URL of a running web app, or pid of a running desktop app"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of tables"),
    screenshot_dir: Path | None = typer.Option(
        None, "--screenshot-dir", help="Directory to save a full-page screenshot into (web apps only)"
    ),
) -> None:
    """Click through a running app's buttons — web (Playwright) or desktop (AT-SPI), auto-detected."""
    if target.isdigit():
        result = DesktopExplorer().explore(int(target))
    else:
        result = SmartExplorer().explore(target, screenshot_dir=screenshot_dir)

    if as_json:
        console.print_json(data=_explore_to_dict(result))
        return

    console.print(f"[bold]Explored {result.url}[/bold] — {result.buttons_found} clickable element(s) found")
    if result.screenshot is not None:
        console.print(f"Screenshot saved to {result.screenshot}")
    _print_issues_table(result.issues)


@app.command()
def visual_diff(
    baseline: Path = typer.Argument(..., help="Baseline screenshot"),
    current: Path = typer.Argument(..., help="Current screenshot to compare against the baseline"),
    threshold: float = typer.Option(0.01, help="Fraction of changed pixels that triggers an issue"),
    diff_output: Path | None = typer.Option(None, "--diff-output", help="Path to save a diff image to"),
    as_json: bool = typer.Option(False, "--json", help="Output raw JSON instead of a table"),
) -> None:
    """Compare two screenshots and report visual regressions."""
    issue = VisualRegressionChecker(threshold=threshold).compare(baseline, current, diff_output)
    issues = (issue,) if issue is not None else ()

    if as_json:
        console.print_json(data=_issues_to_list(issues))
        return

    if not issues:
        console.print("[green]No visual differences found.[/green]")
        return
    _print_issues_table(issues)


def _print_dashboard(issues: tuple[Issue, ...]) -> None:
    scores = compute_health(issues)
    table = Table(title=f"Project Health — Overall: {overall_score(scores):.0f}%")
    table.add_column("Category")
    table.add_column("Score")
    for category, score in scores.items():
        style = "bold red" if score < 50 else "yellow" if score < 80 else "green"
        table.add_row(category, f"[{style}]{score:.0f}%[/{style}]")
    console.print(table)


def _print_stack_table(profile: ProjectProfile) -> None:
    if not profile.detections:
        console.print(f"[yellow]No known stack detected in {profile.root}[/yellow]")
        return

    table = Table(title=f"Project Auditor — Scan: {profile.root}")
    table.add_column("Stack")
    table.add_column("Category")
    table.add_column("Confidence")
    table.add_column("Evidence")
    for detection in sorted(profile.detections, key=lambda d: -d.confidence):
        table.add_row(
            detection.name,
            detection.category.value,
            f"{detection.confidence:.0%}",
            ", ".join(detection.evidence),
        )
    console.print(table)


def _print_issues_table(issues: tuple[Issue, ...]) -> None:
    if not issues:
        console.print("[green]No issues found.[/green]")
        return

    table = Table(title=f"Issues ({len(issues)})")
    table.add_column("Severity")
    table.add_column("Rule")
    table.add_column("Location")
    table.add_column("Line")
    table.add_column("Message")
    for issue in sorted(issues, key=lambda i: (_SEVERITY_RANK[i.severity], str(i.file), i.line or 0)):
        style = _SEVERITY_STYLE[issue.severity]
        table.add_row(
            f"[{style}]{issue.severity.value}[/{style}]",
            issue.rule,
            str(issue.file),
            str(issue.line or ""),
            issue.message,
        )
    console.print(table)


def _issues_to_list(issues: tuple[Issue, ...]) -> list[dict]:
    return [
        {
            "rule": i.rule,
            "severity": i.severity.value,
            "message": i.message,
            "file": str(i.file),
            "line": i.line,
        }
        for i in issues
    ]


def _scan_to_dict(profile: ProjectProfile, issues: tuple[Issue, ...]) -> dict:
    return {
        "root": str(profile.root),
        "detections": [
            {
                "name": d.name,
                "category": d.category.value,
                "confidence": d.confidence,
                "evidence": list(d.evidence),
            }
            for d in profile.detections
        ],
        "issues": _issues_to_list(issues),
    }


def _explore_to_dict(result: ExplorationResult) -> dict:
    return {
        "url": result.url,
        "buttons_found": result.buttons_found,
        "screenshot": str(result.screenshot) if result.screenshot else None,
        "issues": _issues_to_list(result.issues),
    }


if __name__ == "__main__":
    app()
