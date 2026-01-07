"""Main screen with habit list."""

from __future__ import annotations

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Horizontal
from textual.events import Key
from textual.screen import Screen
from textual.widgets import Footer, Header, Input, Static

from dailies.services import HabitService
from dailies.ui.widgets import HabitList


class AddHabitModal(Container):
    """Modal dialog for adding a new habit."""

    DEFAULT_CSS = """
    AddHabitModal {
        width: 100%;
        height: 100%;
        align: center middle;
        display: none;
    }

    AddHabitModal.-visible {
        display: block;
    }

    AddHabitModal > Container {
        width: 50;
        height: auto;
        max-height: 10;
        background: $surface;
        border: thick $primary;
        padding: 1 2;
    }

    AddHabitModal .modal-title {
        width: 100%;
        text-align: center;
        text-style: bold;
        margin-bottom: 1;
    }

    AddHabitModal Input {
        width: 100%;
    }
    """

    def compose(self) -> ComposeResult:
        with Container():
            yield Static("Add New Habit", classes="modal-title")
            yield Input(placeholder="Habit name...", id="habit-input")

    def show(self) -> None:
        """Show the modal and focus input."""
        self.add_class("-visible")
        self.query_one("#habit-input", Input).focus()

    def hide(self) -> None:
        """Hide the modal and clear input."""
        self.remove_class("-visible")
        self.query_one("#habit-input", Input).value = ""

    @property
    def is_visible(self) -> bool:
        """Check if modal is visible."""
        return self.has_class("-visible")


class ConfirmDeleteModal(Container):
    """Modal dialog for confirming habit deletion."""

    DEFAULT_CSS = """
    ConfirmDeleteModal {
        width: 100%;
        height: 100%;
        align: center middle;
        display: none;
    }

    ConfirmDeleteModal.-visible {
        display: block;
    }

    ConfirmDeleteModal > Container {
        width: 50;
        height: auto;
        background: $surface;
        border: thick $error;
        padding: 1 2;
    }

    ConfirmDeleteModal .modal-title {
        width: 100%;
        text-align: center;
        text-style: bold;
        color: $error;
        margin-bottom: 1;
    }

    ConfirmDeleteModal .habit-name {
        width: 100%;
        text-align: center;
        margin-bottom: 1;
    }

    ConfirmDeleteModal .modal-buttons {
        width: 100%;
        height: 3;
        align: center middle;
    }

    ConfirmDeleteModal .modal-buttons Static {
        margin: 0 2;
    }
    """

    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self._habit_name: str = ""
        self._habit_id: str = ""

    def compose(self) -> ComposeResult:
        with Container():
            yield Static("Delete Habit?", classes="modal-title")
            yield Static("", classes="habit-name", id="delete-habit-name")
            with Horizontal(classes="modal-buttons"):
                yield Static("[y] Yes  [n] No")

    def show(self, habit_id: str, habit_name: str) -> None:
        """Show the modal for a specific habit."""
        self._habit_id = habit_id
        self._habit_name = habit_name
        self.query_one("#delete-habit-name", Static).update(f'"{habit_name}"')
        self.add_class("-visible")

    def hide(self) -> None:
        """Hide the modal."""
        self.remove_class("-visible")
        self._habit_id = ""
        self._habit_name = ""

    @property
    def is_visible(self) -> bool:
        """Check if modal is visible."""
        return self.has_class("-visible")

    @property
    def habit_id(self) -> str:
        """Get the habit ID to delete."""
        return self._habit_id


class MainScreen(Screen):
    """Main screen displaying the habit list."""

    BINDINGS = [
        Binding("a", "add_habit", "Add"),
        Binding("d", "delete_habit", "Delete"),
        Binding("c", "show_calendar", "Calendar"),
        Binding("?", "show_help", "Help"),
        Binding("q", "quit", "Quit"),
    ]

    DEFAULT_CSS = """
    MainScreen {
        width: 100%;
        height: 100%;
    }

    MainScreen > Container {
        width: 100%;
        height: 1fr;
    }

    .today-header {
        width: 100%;
        height: 3;
        content-align: center middle;
        background: $primary-darken-2;
        text-style: bold;
    }
    """

    def __init__(self, service: HabitService, **kwargs) -> None:
        super().__init__(**kwargs)
        self.service = service

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(self._get_today_text(), classes="today-header", id="today-header")
        with Container():
            yield HabitList(self.service, id="habit-list")
        yield AddHabitModal(id="add-modal")
        yield ConfirmDeleteModal(id="delete-modal")
        yield Footer()

    def _get_today_text(self) -> str:
        """Get formatted today's date."""
        from datetime import date
        return date.today().strftime("%A, %B %d, %Y")

    @property
    def habit_list(self) -> HabitList:
        """Get the habit list widget."""
        return self.query_one("#habit-list", HabitList)

    @property
    def add_modal(self) -> AddHabitModal:
        """Get the add modal."""
        return self.query_one("#add-modal", AddHabitModal)

    @property
    def delete_modal(self) -> ConfirmDeleteModal:
        """Get the delete modal."""
        return self.query_one("#delete-modal", ConfirmDeleteModal)

    def action_add_habit(self) -> None:
        """Show add habit modal."""
        if not self.delete_modal.is_visible:
            self.add_modal.show()

    def action_delete_habit(self) -> None:
        """Show delete confirmation for selected habit."""
        if self.add_modal.is_visible:
            return

        habit = self.habit_list.get_selected_habit()
        if habit:
            self.delete_modal.show(habit.id, habit.name)

    def action_show_calendar(self) -> None:
        """Switch to calendar view for selected habit."""
        habit = self.habit_list.get_selected_habit()
        if habit:
            from dailies.ui.screens.calendar import CalendarScreen
            self.app.push_screen(CalendarScreen(self.service, habit.id))

    def action_show_help(self) -> None:
        """Show help screen."""
        self.notify(
            "↑↓/jk: Navigate | Space: Toggle | a: Add | d: Delete | c: Calendar | q: Quit",
            title="Keyboard Shortcuts",
            timeout=5,
        )

    def on_key(self, event: Key) -> None:
        """Handle key events for modals."""
        # Handle add modal
        if self.add_modal.is_visible:
            if event.key == "escape":
                self.add_modal.hide()
                event.stop()
            return

        # Handle delete modal
        if self.delete_modal.is_visible:
            if event.key in ("y", "Y"):
                self._confirm_delete()
                event.stop()
            elif event.key in ("n", "N", "escape"):
                self.delete_modal.hide()
                event.stop()
            return

    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle habit name submission."""
        if event.input.id == "habit-input":
            name = event.value.strip()

            # Validate input
            if not name:
                self.notify("Please enter a habit name", severity="warning")
                return

            # Check max length
            max_length = 50
            if len(name) > max_length:
                self.notify(
                    f"Name too long (max {max_length} characters)",
                    title="Invalid Input",
                    severity="warning",
                )
                return

            # Check for duplicates
            existing_names = [h.name.lower() for h in self.service.get_active_habits()]
            if name.lower() in existing_names:
                self.notify(
                    f"Habit '{name}' already exists",
                    title="Duplicate",
                    severity="warning",
                )
                return

            # Add the habit
            try:
                self.service.add_habit(name)
                self.habit_list.refresh_habits()
                self.notify(f"Added: {name}")
            except Exception as e:
                self.notify(
                    f"Failed to add habit: {e}",
                    title="Error",
                    severity="error",
                )

            self.add_modal.hide()

    def _confirm_delete(self) -> None:
        """Delete the habit after confirmation."""
        habit_id = self.delete_modal.habit_id
        habit = self.service.get_habit_by_id(habit_id)
        if habit:
            try:
                self.service.delete_habit(habit_id)
                self.habit_list.refresh_habits()
                self.notify(f"Deleted: {habit.name}")
            except Exception as e:
                self.notify(
                    f"Failed to delete habit: {e}",
                    title="Error",
                    severity="error",
                )
        self.delete_modal.hide()
