import gi

gi.require_version("Atspi", "2.0")
from gi.repository import Atspi

from project_auditor.core.infrastructure.desktop_explorer import DesktopExplorer


class FakeAccessible:
    """Duck-types the subset of Atspi.Accessible that DesktopExplorer touches."""

    def __init__(self, role, name="", n_actions=0, children=(), do_action_result=True, sensitive=True):
        self._role = role
        self._name = name
        self._n_actions = n_actions
        self._children = list(children)
        self._do_action_result = do_action_result
        self._sensitive = sensitive

    def get_role(self):
        return self._role

    def get_role_name(self):
        return self._role.value_nick if hasattr(self._role, "value_nick") else str(self._role)

    def get_name(self):
        return self._name

    def get_n_actions(self):
        return self._n_actions

    def get_child_count(self):
        return len(self._children)

    def get_child_at_index(self, i):
        return self._children[i]

    def get_state_set(self):
        states = {Atspi.StateType.SHOWING}
        if self._sensitive:
            states.add(Atspi.StateType.SENSITIVE)
        return _FakeStateSet(states)

    def do_action(self, index):
        return self._do_action_result


class _FakeStateSet:
    def __init__(self, states):
        self._states = states

    def contains(self, state):
        return state in self._states


def test_collect_clickables_ignores_non_whitelisted_roles():
    table_cell = FakeAccessible(Atspi.Role.TABLE_CELL, name="cell", n_actions=1)
    button = FakeAccessible(Atspi.Role.PUSH_BUTTON, name="Save", n_actions=1)
    root = FakeAccessible(Atspi.Role.FRAME, children=[table_cell, button])

    clickables = DesktopExplorer._collect_clickables(root)

    assert clickables == [button]


def test_check_accessible_name_flags_empty_name():
    unnamed = FakeAccessible(Atspi.Role.PUSH_BUTTON, name="")
    issues = DesktopExplorer._check_accessible_name(unnamed, pid=1234)
    assert any(i.rule == "desktop-explorer:accessibility" for i in issues)


def test_click_flags_failed_activation():
    broken_button = FakeAccessible(Atspi.Role.PUSH_BUTTON, name="Broken", do_action_result=False)
    issues = DesktopExplorer._click(broken_button, pid=1234)
    assert any(i.rule == "desktop-explorer:click-error" for i in issues)
