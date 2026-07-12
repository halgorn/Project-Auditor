from __future__ import annotations

import gi

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi  # noqa: E402

from project_auditor.core.domain.models import Issue, Severity
from project_auditor.core.infrastructure.smart_explorer import ExplorationResult

# ponytail: fixed traversal depth, not adaptive — deep enough for typical
# desktop UI trees; raise if a real app's tree is deeper and gets truncated.
_MAX_DEPTH = 20

# ponytail: role whitelist, not "has any AT-SPI action" — table cells, scroll
# bars, etc. expose actions (Toggle, SetFocus) too and would drown real
# issues in noise (1960 "table cell" hits on one real app). Mirrors
# SmartExplorer's CLICKABLE_SELECTOR narrowness for the desktop equivalent.
_CLICKABLE_ROLES = {
    Atspi.Role.PUSH_BUTTON,
    Atspi.Role.TOGGLE_BUTTON,
    Atspi.Role.CHECK_BOX,
    Atspi.Role.RADIO_BUTTON,
    Atspi.Role.MENU_ITEM,
    Atspi.Role.COMBO_BOX,
    Atspi.Role.LIST_ITEM,
}


class DesktopExplorer:
    """AT-SPI equivalent of SmartExplorer: walks a running desktop app's
    accessibility tree (instead of a DOM) and activates every actionable
    widget it finds. Works for any app that registers with AT-SPI (Qt, GTK)
    — no URL needed, just a pid.
    """

    def explore(self, pid: int) -> ExplorationResult:
        app = self._find_app(pid)
        if app is None:
            return ExplorationResult(
                url=f"pid:{pid}",
                buttons_found=0,
                issues=(
                    Issue(
                        rule="desktop-explorer:not-found",
                        severity=Severity.HIGH,
                        message=(
                            f"No AT-SPI accessible application found for pid {pid} "
                            "(app may not expose accessibility, or AT-SPI bus is unavailable)"
                        ),
                        file=f"pid:{pid}",
                    ),
                ),
                screenshot=None,
            )

        clickables = self._collect_clickables(app)
        issues: list[Issue] = []
        for element in clickables:
            issues.extend(self._check_accessible_name(element, pid))
            issues.extend(self._click(element, pid))

        return ExplorationResult(
            url=f"pid:{pid}",
            buttons_found=len(clickables),
            issues=tuple(issues),
            screenshot=None,
        )

    @staticmethod
    def _find_app(pid: int) -> Atspi.Accessible | None:
        desktop = Atspi.get_desktop(0)
        for i in range(desktop.get_child_count()):
            app = desktop.get_child_at_index(i)
            if app is not None and app.get_process_id() == pid:
                return app
        return None

    @classmethod
    def _collect_clickables(cls, root: Atspi.Accessible) -> list[Atspi.Accessible]:
        clickables: list[Atspi.Accessible] = []
        cls._walk(root, clickables, depth=0)
        return clickables

    @classmethod
    def _walk(cls, acc: Atspi.Accessible | None, out: list[Atspi.Accessible], depth: int) -> None:
        if acc is None or depth > _MAX_DEPTH:
            return
        if acc.get_role() in _CLICKABLE_ROLES and acc.get_n_actions() > 0:
            out.append(acc)
        for i in range(acc.get_child_count()):
            try:
                cls._walk(acc.get_child_at_index(i), out, depth + 1)
            except Exception:
                continue  # some children raise over D-Bus if the app changed mid-walk

    @staticmethod
    def _check_accessible_name(element: Atspi.Accessible, pid: int) -> list[Issue]:
        name = (element.get_name() or "").strip()
        if name:
            return []
        return [
            Issue(
                rule="desktop-explorer:accessibility",
                severity=Severity.MEDIUM,
                message=f"{element.get_role_name()} has no accessible name",
                file=f"pid:{pid}",
            )
        ]

    @staticmethod
    def _click(element: Atspi.Accessible, pid: int) -> list[Issue]:
        states = element.get_state_set()
        if not states.contains(Atspi.StateType.SENSITIVE) or not states.contains(Atspi.StateType.SHOWING):
            return []  # not interactable right now — nothing to flag
        try:
            ok = element.do_action(0)
        except Exception as exc:
            return [
                Issue(
                    rule="desktop-explorer:click-error",
                    severity=Severity.MEDIUM,
                    message=f"{element.get_role_name()} '{element.get_name()}' failed to activate: {exc}",
                    file=f"pid:{pid}",
                )
            ]
        if not ok:
            return [
                Issue(
                    rule="desktop-explorer:click-error",
                    severity=Severity.MEDIUM,
                    message=f"{element.get_role_name()} '{element.get_name()}' did not respond to activation",
                    file=f"pid:{pid}",
                )
            ]
        return []
