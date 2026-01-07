"""Habit list widget."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.message import Message
from textual.widget import Widget
from textual.widgets import Static

from dailies.models import Habit
from dailies.services import HabitService
from dailies.ui.widgets.habit_item import HabitItem


class HabitList(Widget):
    """Scrollable list of habits with keyboard navigation."""

    BINDINGS = [
        Binding("up,k", "move_up", "Move up", show=False),
        Binding("down,j", "move_down", "Move down", show=False),
        Binding("space,enter", "toggle", "Toggle completion", show=False),
    ]

    DEFAULT_CSS = """
    HabitList {
        width: 100%;
        height: 100%;
    }

    HabitList > VerticalScroll {
        width: 100%;
        height: 100%;
    }

    HabitList .empty-message {
        width: 100%;
        height: 100%;
        content-align: center middle;
        color: $text-muted;
    }
    """

    class HabitToggled(Message):
        """Message sent when a habit is toggled."""

        def __init__(self, habit_id: str, completed: bool) -> None:
            self.habit_id = habit_id
            self.completed = completed
            super().__init__()

    class HabitSelected(Message):
        """Message sent when selection changes."""

        def __init__(self, habit_id: str | None) -> None:
            self.habit_id = habit_id
            super().__init__()

    def __init__(self, service: HabitService, **kwargs) -> None:
        super().__init__(**kwargs)
        self.service = service
        self._selected_index: int = 0
        self._habits: list[Habit] = []

    def compose(self) -> ComposeResult:
        """Compose the habit list."""
        yield VerticalScroll()

    def on_mount(self) -> None:
        """Load habits when mounted."""
        self.refresh_habits()

    def refresh_habits(self) -> None:
        """Reload habits from service and rebuild list."""
        self._habits = self.service.get_active_habits()
        container = self.query_one(VerticalScroll)
        container.remove_children()

        if not self._habits:
            container.mount(
                Static("No habits yet. Press 'a' to add one.", classes="empty-message")
            )
            return

        for i, habit in enumerate(self._habits):
            streak = self.service.calculate_streak(habit)
            item = HabitItem(
                habit_id=habit.id,
                name=habit.name,
                completed=habit.is_completed_today(),
                streak=streak,
            )
            container.mount(item)

        # Restore selection (handle empty list case)
        if self._habits:
            self._selected_index = min(self._selected_index, len(self._habits) - 1)
            self._selected_index = max(0, self._selected_index)  # Ensure non-negative
            self._update_selection()
        else:
            self._selected_index = 0
            self.post_message(self.HabitSelected(None))

    def _update_selection(self) -> None:
        """Update visual selection state."""
        items = self.query(HabitItem)
        for i, item in enumerate(items):
            item.selected = i == self._selected_index

        # Post selection message
        if self._habits:
            habit_id = self._habits[self._selected_index].id
            self.post_message(self.HabitSelected(habit_id))
        else:
            self.post_message(self.HabitSelected(None))

    def action_move_up(self) -> None:
        """Move selection up."""
        if self._habits and self._selected_index > 0:
            self._selected_index -= 1
            self._update_selection()

    def action_move_down(self) -> None:
        """Move selection down."""
        if self._habits and self._selected_index < len(self._habits) - 1:
            self._selected_index += 1
            self._update_selection()

    def action_toggle(self) -> None:
        """Toggle the selected habit."""
        if not self._habits:
            return

        habit = self._habits[self._selected_index]
        new_state = self.service.toggle_habit(habit.id)

        if new_state is not None:
            # Update the UI - find item by index
            items = list(self.query(HabitItem))
            if self._selected_index < len(items):
                item = items[self._selected_index]
                item.completed = new_state
                item.update_streak(self.service.calculate_streak(habit))
            self.post_message(self.HabitToggled(habit.id, new_state))

    def get_selected_habit(self) -> Habit | None:
        """Get the currently selected habit."""
        if self._habits:
            return self._habits[self._selected_index]
        return None
