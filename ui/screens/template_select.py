"""Template selection screen."""
import pyxel

from editor.config import Colours, SCREEN_WIDTH, SCREEN_HEIGHT, CHAR_WIDTH
from ui.components import Button, ScrollableList
from .base import Screen


class TemplateSelectScreen(Screen):
    """Template selection dialog."""

    def __init__(self, templates: list[str]):
        self.templates = templates
        self.list = ScrollableList(
            SCREEN_WIDTH // 4, 50,
            SCREEN_WIDTH // 2, 150
        )
        self.list.set_items(templates)

        self.cancel_btn = Button(SCREEN_WIDTH // 2 - 60, 220, "Cancel", 55)
        self.select_btn = Button(SCREEN_WIDTH // 2 + 5, 220, "Select", 55)

    def update(self) -> dict | None:
        """Update screen."""
        selected = self.list.update()
        if selected is not None:
            return {"action": "select", "template": self.templates[selected]}

        if self.cancel_btn.update():
            return {"action": "cancel"}

        if self.select_btn.update() and self.list.selected_index >= 0:
            return {"action": "select", "template": self.templates[self.list.selected_index]}

        if pyxel.btnp(pyxel.KEY_ESCAPE):
            return {"action": "cancel"}

        return None

    def draw(self):
        """Draw template selection."""
        pyxel.rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, Colours.BLACK)

        # Dialog box
        dialog_x = SCREEN_WIDTH // 4 - 10
        dialog_y = 30
        dialog_w = SCREEN_WIDTH // 2 + 20
        dialog_h = 210

        pyxel.rect(dialog_x, dialog_y, dialog_w, dialog_h, Colours.BG_SECONDARY)
        pyxel.rectb(dialog_x, dialog_y, dialog_w, dialog_h, Colours.ACCENT)

        # Title
        title = "Select Template"
        title_x = SCREEN_WIDTH // 2 - len(title) * CHAR_WIDTH // 2
        pyxel.text(title_x, 40, title, Colours.ACCENT)

        self.list.draw()
        self.cancel_btn.draw()
        self.select_btn.draw()
