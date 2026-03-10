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

    def hide(self):
        """Hide the context menu"""
        self.visible = False
        self.items = []

    def update(self) -> str  | None:
        """Update the menu. Returns action string if menus item is clicked."""
        if not self.visible:
            return None

        mx, my = pyxel.mouse_x, pyxel.mouse_y
        menu_height = len(self.items) * self.ITEM_HEIGHT

        #Check mouse is on the menu
        in_menu = (
                self.x <= mx < self.x + CONTEXT_MENU_WIDTH and
                self.y <= my < self.y + menu_height
                )

        if in_menu:
            self.hovered_index = (my - self.y) // self.ITEM_HEIGHT
        else:
            self.hovered_index = -1

        # Click handling
        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            if in_menu and 0 <= self.hovered_index < len(self.items):
                item = self.items[self.hovered_index]
                # Skip the seperators
                if item.action != "seperator":
                    action = item.action
                    self.hide()
                    return action
                else: 
                    self.hide()

        # Escape to close 
        if pyxel.btnp(pyxel.KEY_ESCAPE):
            self.hide()

        return None

    def draw(self):
        """Draw the right-click menu."""
        if not self.visible:
            return
        
        menu_height = len(self.items) * self.ITEM_HEIGHT

        # Shadow
        pyxel.rect(self.x + 2, self.y + 2, CONTEXT_MENU_WIDTH, menu_height, Colours.BLACK)

        # Background
        pyxel.rect(self.x, self.y, CONTEXT_MENU_WIDTH, menu_height, Colours.BG_SECONDARY)
        pyxel.rectb(self.x, self.y, CONTEXT_MENU_WIDTH, menu_height, Colours.BORDER)

        # Items
        for i, item in enumerate(self.items):
            item_y = self.y + i * self.ITEM_HEIGHT
            
            # Seperators
            if item.action == "seperator":
                line_y = item_y + self.ITEM_HEIGHT // 2
                pyxel.line(self.x + 4, line_y, self.x + CONTEXT_MENU_WIDTH - 4, line_y, Colours.BORDER)
                continue

            # Hover highlight
            if i == self.hovered_index:
                pyxel.rect(self.x + 1, item_y, CONTEXT_MENU_WIDTH - 2, self.ITEM_HEIGHT, Colours.ACCENT)

            # Label
            pyxel.text(self.x + PADDING, item_y + PADDING, item.label, Colours.TEXT_PRIMARY)

            #Shortcut
            if item.shortcut:
                shortcut_x = self.x + CONTEXT_MENU_WIDTH - len(item.shortcut) * CHAR_WIDTH - PADDING
                pyxel.text (shortcut_x, item_y + PADDING, item.shortcut, Colours.TEXT_SECONDARY)

def get_editor_menu_items() -> list[MenuItem]:
        """Get the standard right-click menu items."""
        return [
                MenuItem("Insert Image", "insert_image", ""),
                MenuItem("Insert Code", "insert_code", ""),
                MenuItem("Insert Header", "insert_heading", ""),
                MenuItem("---", "seperator", ""),
                MenuItem("Cut", "cut", "Ctrl+X"),
                MenuItem("Copy", "copy", "Ctrl+C"),
                MenuItem("Paste", "paste", "Ctrl+V"),
                MenuItem("---", "seperator", ""),
                MenuItem("Save", "save", "Ctrl+S"),
                MenuItem("Preview", "preview", "Ctrl+P")
                ]
