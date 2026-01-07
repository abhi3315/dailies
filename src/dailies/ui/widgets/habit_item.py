"""Single habit item widget."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.containers import Horizontal
from textual.message import Message
from textual.reactive import reactive
from textual.widget import Widget
from textual.widgets import Static


class HabitItem(Widget):
    """A single habit row displaying name, checkbox, and streak."""

    DEFAULT_CSS = """
    HabitItem {
        width: 100%;
        height: 3;
        layout: horizontal;
    }

    HabitItem:hover {
        background: $surface-lighten-1;
    }

    HabitItem.-selected {
        background: $primary-darken-1;
    }

    HabitItem > Horizontal {
        width: 100%;
        height: 100%;
        padding: 0 2;
    }

    HabitItem .checkbox {
        width: 5;
        height: 100%;
        content-align: left middle;
    }

    HabitItem .name {
        width: 1fr;
        height: 100%;
        content-align: left middle;
    }

    HabitItem .streak {
        width: 10;
        height: 100%;
        content-align: right middle;
    }
    """

    selected: reactive[bool] = reactive(False)

    class Toggled(Message):
        """Message sent when habit completion is toggled."""

        def __init__(self, habit_id: str) -> None:
            self.habit_id = habit_id
            super().__init__()

    class Selected(Message):
        """Message sent when habit is selected."""

        def __init__(self, habit_id: str) -> None:
            self.habit_id = habit_id
            super().__init__()

    def __init__(
        self,
        habit_id: str,
        name: str,
        completed: bool = False,
        streak: int = 0,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.habit_id = habit_id
        self.habit_name = name
        self._completed = completed
        self.streak = streak

    @property
    def completed(self) -> bool:
        """Get completion status."""
        return self._completed

    @completed.setter
    def completed(self, value: bool) -> None:
        """Set completion status and update UI."""
        self._completed = value
        try:
            checkbox = self.query_one(".checkbox", Static)
            checkbox.update(self._checkbox_text())
        except Exception:
            pass

    def compose(self) -> ComposeResult:
        """Compose the habit item layout."""
        with Horizontal():
            yield Static(self._checkbox_text(), classes="checkbox")
            yield Static(self.habit_name, classes="name")
            yield Static(self._streak_text(), classes="streak")

    def _checkbox_text(self) -> str:
        """Get checkbox display text."""
        return "[x]" if self._completed else "[ ]"

    def _streak_text(self) -> str:
        """Get streak display text."""
        if self.streak > 0:
            return f"🔥 {self.streak}"
        return ""

    def watch_selected(self, selected: bool) -> None:
        """React to selection changes."""
        self.set_class(selected, "-selected")

    def update_streak(self, streak: int) -> None:
        """Update the streak display."""
        self.streak = streak
        streak_widget = self.query_one(".streak", Static)
        streak_widget.update(self._streak_text())

    def toggle(self) -> None:
        """Toggle completion and post message."""
        self.completed = not self._completed
        self.post_message(self.Toggled(self.habit_id))
