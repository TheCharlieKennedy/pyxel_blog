"""Right-click context menu."""
import pyxel

from editor.config import Colours, CHAR_WIDTH, CHAR_HEIGHT, PADDING, CONTEXT_MENU_WIDTH

class MenuItem:

  """Individual menu item."""
    def __init__(self, label: str, action: str, shortcut: str = ""):
      self.label = label
      self.action = action
      self.shortcut = shortcut

class ContextMenu:
    """"Right-click menu."""
    ITEM_HEIGHT = CHAR_HEIGHT + PADDING * 2

    def __init__(self):
        self.visible = False
        self.x = 0
        self.y = 0
        self.items: list[MenuItem] = []
        self.hovered_index = -1

    def show(self, x: int, y: int, items: list[MenuItem]):
        """Show menu at cursor position."""
        self.x = x
        self.y = y
        self.items = items
        self.visible = True
        self.hovered_index = -1

        menu_height = len(items) *self.ITEM_HEIGHT
        if self.y + menu_height > pyxel.height:
            self.y = pyxel.height - menu_height
        if self.x + CONTEXT_MENU_WIDTH > pyxel.width:
            self.x = pyxel.width - CONTEXT_MENU_WIDTH

    def hide(self)
        """Hide the context menu"""
        self.visible = False
        self.items = []
