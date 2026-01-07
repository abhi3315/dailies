"""Main Textual application."""

from textual.app import App


class DailiesApp(App):
    """The main Dailies habit tracker application."""

    TITLE = "Dailies"

    def compose(self):
        """Compose the application layout."""
        # Will be implemented in later steps
        yield from []


def main() -> None:
    """Entry point for the application."""
    app = DailiesApp()
    app.run()


if __name__ == "__main__":
    main()
