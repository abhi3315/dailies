"""Calendar screen for viewing habit history."""

from __future__ import annotations

from datetime import date, timedelta

from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, Grid, Horizontal
from textual.screen import Screen
from textual.widgets import Footer, Header, Static

from dailies.services import HabitService


class DayCell(Static):
    """A single day cell in the calendar."""

    DEFAULT_CSS = """
    DayCell {
        width: 5;
        height: 3;
        content-align: center middle;
        border: solid $surface-lighten-1;
    }

    DayCell.-completed {
        background: $success;
        color: $text;
    }

    DayCell.-today {
        border: solid $primary;
    }

    DayCell.-outside {
        color: $text-muted;
    }
    """

    def __init__(self, day: date, completed: bool, is_today: bool, **kwargs) -> None:
        super().__init__(str(day.day), **kwargs)
        self.day = day
        if completed:
            self.add_class("-completed")
        if is_today:
            self.add_class("-today")


class CalendarGrid(Container):
    """Calendar grid showing weeks of habit history."""

    DEFAULT_CSS = """
    CalendarGrid {
        width: 100%;
        height: auto;
        align: center top;
        padding: 1 2;
    }

    CalendarGrid > .weekday-header {
        width: 37;
        height: 1;
        content-align: center middle;
    }

    CalendarGrid > Grid {
        width: 37;
        height: auto;
        grid-size: 7;
        grid-gutter: 0;
    }
    """

    def __init__(self, completions: set[date], weeks: int = 5, **kwargs) -> None:
        super().__init__(**kwargs)
        self.completions = completions
        self.weeks = weeks

    def compose(self) -> ComposeResult:
        # Weekday headers
        yield Static("Mon  Tue  Wed  Thu  Fri  Sat  Sun", classes="weekday-header")

        with Grid():
            today = date.today()
            # Find the Monday of the week `weeks` ago
            start = today - timedelta(days=today.weekday() + (self.weeks - 1) * 7)

            for i in range(self.weeks * 7):
                day = start + timedelta(days=i)
                completed = day in self.completions
                is_today = day == today
                yield DayCell(day, completed, is_today)


class StatsPanel(Container):
    """Panel showing habit statistics."""

    DEFAULT_CSS = """
    StatsPanel {
        width: 100%;
        height: auto;
        padding: 1 2;
        align: center top;
    }

    StatsPanel > Horizontal {
        width: auto;
        height: auto;
        align: center middle;
    }

    StatsPanel .stat-box {
        width: 20;
        height: 5;
        border: solid $surface-lighten-2;
        margin: 0 1;
        padding: 0 1;
    }

    StatsPanel .stat-value {
        width: 100%;
        height: 2;
        content-align: center middle;
        text-style: bold;
    }

    StatsPanel .stat-label {
        width: 100%;
        height: 1;
        content-align: center middle;
        color: $text-muted;
    }
    """

    def __init__(
        self,
        current_streak: int,
        longest_streak: int,
        completion_rate: float,
        **kwargs,
    ) -> None:
        super().__init__(**kwargs)
        self.current_streak = current_streak
        self.longest_streak = longest_streak
        self.completion_rate = completion_rate

    def compose(self) -> ComposeResult:
        with Horizontal():
            with Container(classes="stat-box"):
                yield Static(f"🔥 {self.current_streak}", classes="stat-value")
                yield Static("Current Streak", classes="stat-label")

            with Container(classes="stat-box"):
                yield Static(f"🏆 {self.longest_streak}", classes="stat-value")
                yield Static("Best Streak", classes="stat-label")

            with Container(classes="stat-box"):
                yield Static(f"{self.completion_rate:.0%}", classes="stat-value")
                yield Static("Last 30 Days", classes="stat-label")


class CalendarScreen(Screen):
    """Screen showing calendar view and stats for a habit."""

    BINDINGS = [
        Binding("escape,q", "go_back", "Back"),
        Binding("?", "show_help", "Help"),
    ]

    DEFAULT_CSS = """
    CalendarScreen {
        width: 100%;
        height: 100%;
    }

    CalendarScreen .habit-title {
        width: 100%;
        height: 3;
        content-align: center middle;
        background: $primary-darken-2;
        text-style: bold;
    }

    CalendarScreen .content {
        width: 100%;
        height: 1fr;
        align: center top;
    }

    CalendarScreen .legend {
        width: 100%;
        height: 3;
        content-align: center middle;
        color: $text-muted;
    }
    """

    def __init__(self, service: HabitService, habit_id: str, **kwargs) -> None:
        super().__init__(**kwargs)
        self.service = service
        self.habit_id = habit_id

    def compose(self) -> ComposeResult:
        habit = self.service.get_habit_by_id(self.habit_id)
        if not habit:
            yield Header()
            yield Static("Habit not found", classes="habit-title")
            yield Footer()
            return

        current_streak = self.service.calculate_streak(habit)
        longest_streak = self.service.calculate_longest_streak(habit)
        completion_rate = self.service.get_completion_rate(habit, days=30)

        yield Header()
        yield Static(f"📊 {habit.name}", classes="habit-title")

        with Container(classes="content"):
            yield StatsPanel(current_streak, longest_streak, completion_rate)
            yield CalendarGrid(habit.completions, weeks=5)
            yield Static("■ Completed  □ Missed  [border] Today", classes="legend")

        yield Footer()

    def action_go_back(self) -> None:
        """Return to main screen."""
        self.app.pop_screen()

    def action_show_help(self) -> None:
        """Show help."""
        self.notify("Esc/q: Go back", title="Keyboard Shortcuts", timeout=3)
