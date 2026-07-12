# 🔎 Project Auditor

> **Your AI Quality Engineer.**

Automatically analyze your entire application and discover broken features, inconsistent UX, dead code, accessibility issues, performance bottlenecks, and technical debt before your users do.

---

## Why?

AI-generated software is faster to build than ever.

Unfortunately, it also introduces new problems:

- Buttons that do nothing
- Missing loading indicators
- Inconsistent user experience
- Duplicate components
- Dead code
- Broken workflows
- Missing feedback
- Accessibility issues
- Visual inconsistencies
- Forgotten TODOs
- Technical debt

Project Auditor automatically scans your project and tells you exactly what needs attention.

---

# Install

Requires Python 3.13+ and [uv](https://docs.astral.sh/uv/).

```bash
# global CLI, usable from any project on your machine
uv tool install --python 3.13 --editable .

# or, local dev venv
uv venv --python 3.13
uv pip install -e ".[dev]"
playwright install chromium   # only needed for `explore`
```

---

# Usage

```bash
# scan any project's stack + static analysis issues
project-auditor scan /path/to/project
project-auditor scan .  --json
project-auditor scan .  --report audit.html   # .md / .html / .sarif / .pdf

# click through a running web app (Smart Explorer + axe accessibility scan)
project-auditor explore http://localhost:3000 --screenshot-dir ./screenshots

# click through a running desktop app instead (AT-SPI, Linux Qt/GTK — pass its pid)
project-auditor explore <pid>

# compare two screenshots for visual regressions
project-auditor visual-diff before.png after.png --threshold 0.01 --diff-output diff.png

# explore multiple pages and flag buttons that behave inconsistently across them
project-auditor consistency http://localhost:3000/a http://localhost:3000/b

# per-category health score (Security, Consistency, Accessibility, UI, Performance)
project-auditor dashboard .

# sample CPU/RAM of a running process for a fixed window, flag leaks / sustained high CPU
project-auditor monitor <pid> --duration 10
```

Run `project-auditor --help` or `project-auditor <command> --help` for full options.

> Note: only what's marked `v1` below is implemented today — see [Roadmap](#roadmap).

---

# Features

## 🖥 UI Audit

- Detect broken buttons
- Missing loading indicators
- Missing progress bars
- Missing feedback
- Empty states
- Broken dialogs
- Navigation issues

---

## 🎨 UX Audit

Analyze consistency across the entire application.

Checks:

- Colors
- Typography
- Icons
- Padding
- Spacing
- Disabled states
- Hover states
- Dark Mode
- Responsive layouts

---

## ⚙ Functional Audit

Automatically validates:

- Buttons
- Forms
- Dialogs
- APIs
- CRUD operations
- Navigation
- User flows

---

## 🚀 Smart Explorer

Powered by Playwright.

Automatically:

- Opens every page
- Clicks every button
- Fills forms
- Tests menus
- Navigates through the application
- Captures screenshots
- Detects runtime failures

---

## 🧠 AI Consistency Engine

Learns your application's behavior.

Example:

Every **Scan** button should:

✅ Disable itself

✅ Show a spinner

✅ Display progress

✅ Show a success message

If one page behaves differently...

Project Auditor reports it automatically.

---

## 🔍 Static Analysis

Detects:

- Dead code
- Duplicate components
- Unused files
- Unused routes
- TODO/FIXME
- Hardcoded secrets
- Duplicate APIs
- Large files
- Circular dependencies

---

## 📈 Performance

Monitor:

- CPU
- RAM
- Memory leaks
- Startup time
- Response time
- Exceptions
- Logs

---

## ♿ Accessibility

Powered by axe-core.

Checks:

- WCAG
- ARIA
- Contrast
- Keyboard navigation
- Screen reader support
- Focus order

---

## 📸 Visual Regression

Compare screenshots between versions and detect:

- Layout shifts
- Missing components
- Broken spacing
- Unexpected UI changes

---

## 📊 Dashboard

```text
Project Health

95%

UI

91%

UX

82%

Performance

98%

Accessibility

94%

Consistency

76%

Security

100%
```

---

# Example Report

```text
Memory Cleaner

Status

Incomplete

Problems

• Missing loading spinner

• Button stays enabled

• No progress feedback

Priority

HIGH

Estimated Fix

5 minutes
```

---

# Architecture

```text
                Project Auditor

                    Scanner
                       │
       ┌───────────────┼───────────────┐
       │               │               │
 Static Analyzer   Runtime Tests   Smart Explorer
       │               │               │
       └───────────────┼───────────────┘
                       │
           AI Consistency Engine
                       │
        HTML • Markdown • Dashboard
```

---

# Roadmap

## v1 ✅ implemented

- Project Scanner (Git, Docker, CI/CD, Node, React, Angular, Electron, Python, Unity, Qt, ASP.NET, Flutter detection)
- Static Analysis (TODO/FIXME, hardcoded secrets, unused imports, commented-out code, dead functions/classes, duplicate files, orphan assets)
- Smart Explorer (Playwright click-through + axe-core accessibility scan)
- Desktop Smart Explorer (AT-SPI click-through for Linux Qt/GTK apps — pass a pid instead of a URL; flags missing accessible names and dead clicks, no accessibility scan or screenshot yet)
- Visual Regression (screenshot diffing)
- Runtime Analysis (CPU/RAM/thread sampling, memory & thread leak heuristics, sustained high-CPU, crash detection)
- Consistency Engine (heuristic: flags buttons with the same label behaving differently — disable/spinner state — across pages)
- Dashboard (per-category health score: Security, Consistency, Accessibility, UI, Performance)
- Markdown / HTML / SARIF / PDF Reports

## v2

- LLM-based Consistency Engine (semantic pattern learning beyond disable/spinner heuristics — needs a model provider, deferred until one is chosen)
- Audit-packs plugin system
- Local AI Support (Ollama)
- GitHub Action
- VSCode Extension
- CI/CD Integration

## v3

- Auto Fix Suggestions
- Auto Pull Requests
- Auto Refactoring
- Unity Support
- Electron Support
- Desktop Applications (Windows UI Automation / macOS NSAccessibility — Linux AT-SPI covered in v1)

---

# Tech Stack

- Python
- FastAPI
- React
- Playwright
- Tree-sitter
- Ruff
- SQLite
- Ollama
- axe-core

---

# License

MIT

---

# Contributing

Contributions are welcome!

Feel free to open issues, submit pull requests, or suggest new auditing modules.

---

# Vision

Project Auditor aims to become the **standard quality assurance platform for AI-generated software**.

Instead of asking an LLM to analyze thousands of lines of code, developers receive an automated, structured audit highlighting the highest-priority issues first.

Build faster.

Ship better.

Sleep peacefully.
