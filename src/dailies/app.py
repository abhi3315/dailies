"""Main Textual application."""

from textual.app import App

from dailies.services import get_habit_service
from dailies.ui.screens.main import MainScreen


class DailiesApp(App):
    """The main Dailies habit tracker application."""

    TITLE = "Dailies"
    SUB_TITLE = "Track your daily habits"

    CSS = """
    Screen {
        background: $background;
    }
    """

    def on_mount(self) -> None:
        """Set up the application on mount."""
        service = get_habit_service()
        self.push_screen(MainScreen(service))


def main() -> None:
    """Entry point for the application."""
    app = DailiesApp()
    app.run()


if __name__ == "__main__":
    main()
