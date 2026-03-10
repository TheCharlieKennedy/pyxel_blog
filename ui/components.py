"""Reusable Pyxel UI components."""
import pyxel

from editor.config import (
    Colours, CHAR_WIDTH, CHAR_HEIGHT, LINE_HEIGHT, PADDING,
    BUTTON_HEIGHT, INPUT_HEIGHT, CURSOR_BLINK_RATE
)


class Button:
    """Clickable button component."""

    def __init__(self, x: int, y: int, text: str, width: int = None):
        self.x = x
        self.y = y
        self.text = text
        self.width = width or (len(text) * CHAR_WIDTH + PADDING * 2)
        self.height = BUTTON_HEIGHT
        self.hovered = False
        self.pressed = False

    def update(self) -> bool:
        """Update button state. Returns True if clicked."""
        mx, my = pyxel.mouse_x, pyxel.mouse_y
        self.hovered = (
            self.x <= mx < self.x + self.width and
            self.y <= my < self.y + self.height
        )

        clicked = False
        if self.hovered and pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            self.pressed = True
        if self.pressed and pyxel.btnr(pyxel.MOUSE_BUTTON_LEFT):
            clicked = self.hovered
            self.pressed = False

        return clicked

    def draw(self):
        """Draw the button."""
        if self.pressed and self.hovered:
            bg_color = Colours.ACCENT
        elif self.hovered:
            bg_color = Colours.ACCENT_HOVER
        else:
            bg_color = Colours.BG_SECONDARY

        pyxel.rect(self.x, self.y, self.width, self.height, bg_color)
        pyxel.rectb(self.x, self.y, self.width, self.height, Colours.BORDER)

        text_x = self.x + (self.width - len(self.text) * CHAR_WIDTH) // 2
        text_y = self.y + (self.height - CHAR_HEIGHT) // 2
        pyxel.text(text_x, text_y, self.text, Colours.TEXT_PRIMARY)


class TextInput:
    """Single-line text input field."""

    def __init__(self, x: int, y: int, width: int, placeholder: str = ""):
        self.x = x
        self.y = y
        self.width = width
        self.height = INPUT_HEIGHT
        self.placeholder = placeholder
        self.text = ""
        self.cursor_pos = 0
        self.focused = False
        self.cursor_visible = True
        self._blink_counter = 0
        self.scroll_offset = 0

    def update(self) -> bool:
        """Update input. Returns True if Enter pressed."""
        # Click to focus
        mx, my = pyxel.mouse_x, pyxel.mouse_y
        if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
            self.focused = (
                self.x <= mx < self.x + self.width and
                self.y <= my < self.y + self.height
            )
            if self.focused:
                # Position cursor based on click
                rel_x = mx - self.x - PADDING + self.scroll_offset
                self.cursor_pos = min(len(self.text), max(0, rel_x // CHAR_WIDTH))

        if not self.focused:
            return False

        # Cursor blink
        self._blink_counter += 1
        if self._blink_counter >= CURSOR_BLINK_RATE:
            self.cursor_visible = not self.cursor_visible
            self._blink_counter = 0

        # Text input
        enter_pressed = False

        # Handle special keys
        if pyxel.btnp(pyxel.KEY_BACKSPACE, hold=10, repeat=2):
            if self.cursor_pos > 0:
                self.text = self.text[:self.cursor_pos-1] + self.text[self.cursor_pos:]
                self.cursor_pos -= 1
        elif pyxel.btnp(pyxel.KEY_DELETE, hold=10, repeat=2):
            if self.cursor_pos < len(self.text):
                self.text = self.text[:self.cursor_pos] + self.text[self.cursor_pos+1:]
        elif pyxel.btnp(pyxel.KEY_LEFT, hold=10, repeat=2):
            self.cursor_pos = max(0, self.cursor_pos - 1)
        elif pyxel.btnp(pyxel.KEY_RIGHT, hold=10, repeat=2):
            self.cursor_pos = min(len(self.text), self.cursor_pos + 1)
        elif pyxel.btnp(pyxel.KEY_HOME):
            self.cursor_pos = 0
        elif pyxel.btnp(pyxel.KEY_END):
            self.cursor_pos = len(self.text)
        elif pyxel.btnp(pyxel.KEY_RETURN):
            enter_pressed = True
        else:
            # Regular character input
            char = self._get_input_char()
            if char:
                self.text = self.text[:self.cursor_pos] + char + self.text[self.cursor_pos:]
                self.cursor_pos += 1
                self.cursor_visible = True
                self._blink_counter = 0

        # Scroll to keep cursor visible
        visible_chars = (self.width - PADDING * 2) // CHAR_WIDTH
        cursor_screen_pos = self.cursor_pos - self.scroll_offset
        if cursor_screen_pos < 0:
            self.scroll_offset = self.cursor_pos
        elif cursor_screen_pos >= visible_chars:
            self.scroll_offset = self.cursor_pos - visible_chars + 1

        return enter_pressed

    def _get_input_char(self) -> str | None:
        """Get typed character if any."""
        shift = pyxel.btn(pyxel.KEY_LSHIFT) or pyxel.btn(pyxel.KEY_RSHIFT)

        # Letters
        for key in range(pyxel.KEY_A, pyxel.KEY_Z + 1):
            if pyxel.btnp(key, hold=15, repeat=2):
                char = chr(ord('a') + (key - pyxel.KEY_A))
                return char.upper() if shift else char

        # Numbers
        number_shifts = ")!@#$%^&*("
        for i, key in enumerate(range(pyxel.KEY_0, pyxel.KEY_9 + 1)):
            if pyxel.btnp(key, hold=15, repeat=2):
                return number_shifts[i] if shift else str(i)

        # Common punctuation
        punct_map = {
            pyxel.KEY_SPACE: (' ', ' '),
            pyxel.KEY_MINUS: ('-', '_'),
            pyxel.KEY_EQUALS: ('=', '+'),
            pyxel.KEY_LEFTBRACKET: ('[', '{'),
            pyxel.KEY_RIGHTBRACKET: (']', '}'),
            pyxel.KEY_SEMICOLON: (';', ':'),
            pyxel.KEY_QUOTE: ("'", '"'),
            pyxel.KEY_COMMA: (',', '<'),
            pyxel.KEY_PERIOD: ('.', '>'),
            pyxel.KEY_SLASH: ('/', '?'),
            pyxel.KEY_BACKSLASH: ('\\', '|'),
            pyxel.KEY_BACKQUOTE: ('`', '~'),
        }

        for key, (normal, shifted) in punct_map.items():
            if pyxel.btnp(key, hold=15, repeat=2):
                return shifted if shift else normal

        return None

    def draw(self):
        """Draw the input field."""
        # Background
        bg_color = Colours.BG_PRIMARY if self.focused else Colours.BG_SECONDARY
        pyxel.rect(self.x, self.y, self.width, self.height, bg_color)
        pyxel.rectb(self.x, self.y, self.width, self.height,
                    Colours.ACCENT if self.focused else Colours.BORDER)

        # Text or placeholder
        text_y = self.y + (self.height - CHAR_HEIGHT) // 2
        visible_chars = (self.width - PADDING * 2) // CHAR_WIDTH

        if self.text:
            visible_text = self.text[self.scroll_offset:self.scroll_offset + visible_chars]
            pyxel.text(self.x + PADDING, text_y, visible_text, Colours.TEXT_PRIMARY)
        elif not self.focused:
            pyxel.text(self.x + PADDING, text_y, self.placeholder[:visible_chars],
                       Colours.TEXT_SECONDARY)

        # Cursor
        if self.focused and self.cursor_visible:
            cursor_x = self.x + PADDING + (self.cursor_pos - self.scroll_offset) * CHAR_WIDTH
            pyxel.rect(cursor_x, self.y + 2, 1, self.height - 4, Colours.TEXT_PRIMARY)


class ScrollableList:
    """Scrollable list of selectable items."""

    def __init__(self, x: int, y: int, width: int, height: int):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.items: list[str] = []
        self.selected_index = -1
        self.scroll_offset = 0
        self.item_height = LINE_HEIGHT + 2

    def set_items(self, items: list[str]):
        """Set the list items."""
        self.items = items
        self.selected_index = 0 if items else -1
        self.scroll_offset = 0

    def update(self) -> int | None:
        """Update list. Returns selected index if item clicked/Enter pressed."""
        if not self.items:
            return None

        visible_count = self.height // self.item_height

        # Mouse selection
        mx, my = pyxel.mouse_x, pyxel.mouse_y
        if (self.x <= mx < self.x + self.width and
            self.y <= my < self.y + self.height):

            # Scroll wheel
            if pyxel.mouse_wheel != 0:
                self.scroll_offset -= pyxel.mouse_wheel
                self.scroll_offset = max(0, min(
                    len(self.items) - visible_count,
                    self.scroll_offset
                ))

            # Click to select
            if pyxel.btnp(pyxel.MOUSE_BUTTON_LEFT):
                rel_y = my - self.y
                clicked_index = self.scroll_offset + rel_y // self.item_height
                if 0 <= clicked_index < len(self.items):
                    self.selected_index = clicked_index

        # Keyboard navigation
        if pyxel.btnp(pyxel.KEY_UP, hold=10, repeat=3):
            self.selected_index = max(0, self.selected_index - 1)
        if pyxel.btnp(pyxel.KEY_DOWN, hold=10, repeat=3):
            self.selected_index = min(len(self.items) - 1, self.selected_index + 1)
        if pyxel.btnp(pyxel.KEY_PAGEUP):
            self.selected_index = max(0, self.selected_index - visible_count)
        if pyxel.btnp(pyxel.KEY_PAGEDOWN):
            self.selected_index = min(len(self.items) - 1,
                                       self.selected_index + visible_count)

        # Keep selection visible
        if self.selected_index < self.scroll_offset:
            self.scroll_offset = self.selected_index
        elif self.selected_index >= self.scroll_offset + visible_count:
            self.scroll_offset = self.selected_index - visible_count + 1

        # Enter to confirm
        if pyxel.btnp(pyxel.KEY_RETURN) and self.selected_index >= 0:
            return self.selected_index

        return None

    def draw(self):
        """Draw the list."""
        # Background
        pyxel.rect(self.x, self.y, self.width, self.height, Colours.BG_PRIMARY)
        pyxel.rectb(self.x, self.y, self.width, self.height, Colours.BORDER)

        if not self.items:
            pyxel.text(self.x + PADDING, self.y + PADDING, "No items",
                       Colours.TEXT_SECONDARY)
            return

        visible_count = self.height // self.item_height

        for i in range(visible_count):
            item_index = self.scroll_offset + i
            if item_index >= len(self.items):
                break

            item_y = self.y + i * self.item_height

            # Selection highlight
            if item_index == self.selected_index:
                pyxel.rect(self.x + 1, item_y, self.width - 2,
                           self.item_height, Colours.ACCENT)

            # Item text (truncate if too long)
            max_chars = (self.width - PADDING * 2) // CHAR_WIDTH
            text = self.items[item_index][:max_chars]
            pyxel.text(self.x + PADDING, item_y + 2, text, Colours.TEXT_PRIMARY)

        # Scrollbar
        if len(self.items) > visible_count:
            scrollbar_height = max(10, self.height * visible_count // len(self.items))
            scrollbar_y = self.y + (self.height - scrollbar_height) * self.scroll_offset // (len(self.items) - visible_count)
            pyxel.rect(self.x + self.width - 4, scrollbar_y, 3, scrollbar_height, Colours.DARK_GRAY)
