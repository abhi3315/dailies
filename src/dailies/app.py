"""Main Textual application."""

from __future__ import annotations

import logging
from pathlib import Path

from textual.app import App

from dailies.services import get_habit_service
from dailies.ui.screens.main import MainScreen

# Set up logging
logging.basicConfig(
    level=logging.WARNING,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)


class DailiesApp(App):
    """The main Dailies habit tracker application."""

    TITLE = "Dailies"
    SUB_TITLE = "Track your daily habits"

    # Load CSS from file
    CSS_PATH = Path(__file__).parent / "ui" / "styles.tcss"

    BINDINGS = [
        ("q", "quit", "Quit"),
        ("ctrl+c", "quit", "Quit"),
    ]

    def on_mount(self) -> None:
        """Set up the application on mount."""
        try:
            service = get_habit_service()
            self.push_screen(MainScreen(service))
        except Exception as e:
            self.notify(
                f"Failed to load data: {e}",
                title="Error",
                severity="error",
                timeout=10,
            )
            # Still push the screen with a fresh service
            from dailies.services import HabitService
            self.push_screen(MainScreen(HabitService()))


def main() -> None:
    """Entry point for the application."""
    app = DailiesApp()
    app.run()


if __name__ == "__main__":
    main()
