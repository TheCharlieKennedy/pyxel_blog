"""Screen base class."""


class Screen:
    """Screen base class. All screens must implement an update() and draw()."""

    def update(self) -> dict | None:
        """Update screen. Returns action dict or None."""
        raise NotImplementedError

    def draw(self):
        """Draw the screen."""
        raise NotImplementedError
