"""Entry point for the Shortcut Maker application."""

from shortcut_maker.app import ShortcutMakerApp


def main() -> None:
    """Run the Shortcut Maker TUI application."""
    app = ShortcutMakerApp()
    app.run()


if __name__ == "__main__":
    main()
