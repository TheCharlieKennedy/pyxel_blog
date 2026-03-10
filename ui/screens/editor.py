"""Editor screen."""
import pyxel
from datetime import date

from editor.config import (
    Colours, SCREEN_WIDTH, SCREEN_HEIGHT, CHAR_WIDTH,
    LINE_HEIGHT, PADDING, CURSOR_BLINK_RATE
)
from ui.components import Button, TextInput
from ui.context_menu import ContextMenu, get_editor_menu_items
from core.post import Post
from .base import Screen


class EditorScreen(Screen):
    """Editing screen."""

    def __init__(self, post: Post = None):
        self.post = post or Post(
            title="New Post",
            pub_date=date.today(),
            content="",
            draft=True
        )

        # Text buffer (list of lines)
        self.lines = self.post.content.split('\n') if self.post.content else [""]
        self.cursor_row = 0
        self.cursor_col = 0
        self.scroll_row = 0
        self.cursor_visible = True
        self._blink_counter = 0

        # UI elements
        self.title_input = TextInput(50, 5, 200, "Post title")
        self.title_input.text = self.post.title

        self.save_btn = Button(SCREEN_WIDTH - PADDING - 50, 5, "Save", 50)
        self.back_btn = Button(PADDING, 5, "Back", 40)
        self.preview_btn = Button(SCREEN_WIDTH - PADDING - 110, 5, "Preview", 55)
        self.draft_btn = Button(260, 5, "Draft: ON" if self.post.draft else "Draft: OFF", 70)
        self.context_menu = ContextMenu()

        # Editor area
        self.editor_y = 25
        self.editor_height = SCREEN_HEIGHT - self.editor_y - 20
        self.visible_lines = self.editor_height // LINE_HEIGHT

        # Status
        self.status_message = ""
        self.status_timer = 0

    def update(self) -> dict | None:
        """Update editor. Returns action dict or None."""
        # Context menu
        if self.context_menu.visible:
                action = self.context_menu.update()
                if action:
                    return self._handle_context_action(action)
                return None

        #Right-click for menu
        if pyxel.btnp(pyxel.MOUSE_BUTTON_RIGHT):
            self.context_menu.show(pyxel.mouse_x, pyxel.mouse_y, get_editor_menu_items())

        # Title input
        self.title_input.update()
        self.post.title = self.title_input.text

        # Buttons
        if self.back_btn.update():
            return {"action": "back"}

        if self.save_btn.update():
            return {"action": "save", "post": self._get_updated_post()}

        if self.preview_btn.update():
            return {"action": "preview", "post": self._get_updated_post()}

        if self.draft_btn.update():
            self.post.draft = not self.post.draft
            self.draft_btn.text = f"Draft: {'ON' if self.post.draft else 'OFF'}"

        # Keyboard shortcuts
        ctrl = pyxel.btn(pyxel.KEY_LCTRL) or pyxel.btn(pyxel.KEY_RCTRL)
        if ctrl:
            if pyxel.btnp(pyxel.KEY_S):
                return {"action": "save", "post": self._get_updated_post()}
            if pyxel.btnp(pyxel.KEY_P):
                return {"action": "preview", "post": self._get_updated_post()}

        # Editor input (only if not in title field)
        if not self.title_input.focused:
            self._handle_editor_input()

        # Cursor blink
        self._blink_counter += 1
        if self._blink_counter >= CURSOR_BLINK_RATE:
            self.cursor_visible = not self.cursor_visible
            self._blink_counter = 0

        # Status message timeout
        if self.status_timer > 0:
            self.status_timer -= 1
            if self.status_timer == 0:
                self.status_message = ""

        return None

    def _handle_context_action(self, action:str) -> dict | None:
        """Handle Right-click menu actions."""
        if action == "insert_image":
            return {"action": "insert_image", "callback": self._insert_text}
        elif action == "insert_code":
            self.insert_text("\n'''\n\n'''\n")
        elif action == "insert_heading":
            self.insert_text("\n## ")
        elif action == "":
            return {"action": "save", "post": self._get_updated_post()}
        elif action == "preview":
            return {"action": "preview", "post": self._get_updated_post()}
        return None

    def _handle_editor_input(self):
        """Handle keyboard input for the editor."""
        # Navigation
        if pyxel.btnp(pyxel.KEY_UP, hold=10, repeat=2):
            self.cursor_row = max(0, self.cursor_row - 1)
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))
        if pyxel.btnp(pyxel.KEY_DOWN, hold=10, repeat=2):
            self.cursor_row = min(len(self.lines) - 1, self.cursor_row + 1)
            self.cursor_col = min(self.cursor_col, len(self.lines[self.cursor_row]))
        if pyxel.btnp(pyxel.KEY_LEFT, hold=10, repeat=2):
            if self.cursor_col > 0:
                self.cursor_col -= 1
            elif self.cursor_row > 0:
                self.cursor_row -= 1
                self.cursor_col = len(self.lines[self.cursor_row])
        if pyxel.btnp(pyxel.KEY_RIGHT, hold=10, repeat=2):
            if self.cursor_col < len(self.lines[self.cursor_row]):
                self.cursor_col += 1
            elif self.cursor_row < len(self.lines) - 1:
                self.cursor_row += 1
                self.cursor_col = 0
        if pyxel.btnp(pyxel.KEY_HOME):
            self.cursor_col = 0
        if pyxel.btnp(pyxel.KEY_END):
            self.cursor_col = len(self.lines[self.cursor_row])

        # Editing
        if pyxel.btnp(pyxel.KEY_RETURN):
            current_line = self.lines[self.cursor_row]
            self.lines[self.cursor_row] = current_line[:self.cursor_col]
            self.lines.insert(self.cursor_row + 1, current_line[self.cursor_col:])
            self.cursor_row += 1
            self.cursor_col = 0

        if pyxel.btnp(pyxel.KEY_BACKSPACE, hold=10, repeat=2):
            if self.cursor_col > 0:
                line = self.lines[self.cursor_row]
                self.lines[self.cursor_row] = line[:self.cursor_col-1] + line[self.cursor_col:]
                self.cursor_col -= 1
            elif self.cursor_row > 0:
                prev_line = self.lines[self.cursor_row - 1]
                self.cursor_col = len(prev_line)
                self.lines[self.cursor_row - 1] = prev_line + self.lines[self.cursor_row]
                del self.lines[self.cursor_row]
                self.cursor_row -= 1

        if pyxel.btnp(pyxel.KEY_DELETE, hold=10, repeat=2):
            line = self.lines[self.cursor_row]
            if self.cursor_col < len(line):
                self.lines[self.cursor_row] = line[:self.cursor_col] + line[self.cursor_col+1:]
            elif self.cursor_row < len(self.lines) - 1:
                self.lines[self.cursor_row] = line + self.lines[self.cursor_row + 1]
                del self.lines[self.cursor_row + 1]

        if pyxel.btnp(pyxel.KEY_TAB):
            line = self.lines[self.cursor_row]
            self.lines[self.cursor_row] = line[:self.cursor_col] + "  " + line[self.cursor_col:]
            self.cursor_col += 2

        # Regular character input
        char = self._get_char_input()
        if char:
            line = self.lines[self.cursor_row]
            self.lines[self.cursor_row] = line[:self.cursor_col] + char + line[self.cursor_col:]
            self.cursor_col += 1
            self.cursor_visible = True
            self._blink_counter = 0

        # Keep cursor on screen
        if self.cursor_row < self.scroll_row:
            self.scroll_row = self.cursor_row
        elif self.cursor_row >= self.scroll_row + self.visible_lines:
            self.scroll_row = self.cursor_row - self.visible_lines + 1

    def _get_char_input(self) -> str | None:
        """Get typed character."""
        shift = pyxel.btn(pyxel.KEY_LSHIFT) or pyxel.btn(pyxel.KEY_RSHIFT)
        ctrl = pyxel.btn(pyxel.KEY_LCTRL) or pyxel.btn(pyxel.KEY_RCTRL)

        if ctrl:
            return None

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

        # Punctuation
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

    def _insert_text(self, text: str):
        """Insert text at cursor position."""
        lines_to_insert = text.split('\n')
        current_line = self.lines[self.cursor_row]

        first_part = current_line[:self.cursor_col]
        last_part = current_line[self.cursor_col:]

        if len(lines_to_insert) == 1:
            self.lines[self.cursor_row] = first_part + lines_to_insert[0] + last_part
            self.cursor_col += len(lines_to_insert[0])
        else:
            self.lines[self.cursor_row] = first_part + lines_to_insert[0]
            for i, line in enumerate(lines_to_insert[1:-1], 1):
                self.lines.insert(self.cursor_row + i, line)
            self.lines.insert(self.cursor_row + len(lines_to_insert) - 1,
                             lines_to_insert[-1] + last_part)
            self.cursor_row += len(lines_to_insert) - 1
            self.cursor_col = len(lines_to_insert[-1])

    def _get_updated_post(self) -> Post:
        """Get post with current content."""
        self.post.title = self.title_input.text
        self.post.content = '\n'.join(self.lines)
        if not self.post.file_path:
            self.post.updated_date = None
        else:
            self.post.updated_date = date.today()
        return self.post

    def set_status(self, message: str, duration: int = 90):
        """Show status message."""
        self.status_message = message
        self.status_timer = duration

    def draw(self):
        """Draw the editor screen."""
        pyxel.cls(Colours.BG_PRIMARY)

        # Top bar
        pyxel.rect(0, 0, SCREEN_WIDTH, 20, Colours.BG_SECONDARY)
        self.back_btn.draw()
        self.title_input.draw()
        self.draft_btn.draw()
        self.preview_btn.draw()
        self.save_btn.draw()

        # Editor area background
        pyxel.rect(0, self.editor_y, SCREEN_WIDTH, self.editor_height, Colours.BG_PRIMARY)

        # Line numbers gutter
        gutter_width = 25
        pyxel.rect(0, self.editor_y, gutter_width, self.editor_height, Colours.BG_SECONDARY)

        # Draw visible lines
        for i in range(self.visible_lines):
            line_index = self.scroll_row + i
            if line_index >= len(self.lines):
                break

            y = self.editor_y + i * LINE_HEIGHT

            # Line number
            line_num = str(line_index + 1).rjust(3)
            pyxel.text(2, y + 1, line_num, Colours.TEXT_SECONDARY)

            # Line content with simple syntax highlighting
            line = self.lines[line_index]
            color = Colours.TEXT_PRIMARY
            if line.startswith('#'):
                color = Colours.ACCENT
            elif line.startswith('```'):
                color = Colours.ORANGE
            elif line.startswith('- ') or line.startswith('* '):
                color = Colours.GREEN

            visible_chars = (SCREEN_WIDTH - gutter_width - PADDING) // CHAR_WIDTH
            display_line = line[:visible_chars]
            pyxel.text(gutter_width + PADDING, y + 1, display_line, color)

        # Cursor
        if self.cursor_visible and not self.title_input.focused:
            cursor_screen_row = self.cursor_row - self.scroll_row
            if 0 <= cursor_screen_row < self.visible_lines:
                cursor_x = gutter_width + PADDING + self.cursor_col * CHAR_WIDTH
                cursor_y = self.editor_y + cursor_screen_row * LINE_HEIGHT
                pyxel.rect(cursor_x, cursor_y, 1, LINE_HEIGHT, Colours.TEXT_PRIMARY)

        # Status bar
        status_y = SCREEN_HEIGHT - 15
        pyxel.rect(0, status_y, SCREEN_WIDTH, 15, Colours.BG_SECONDARY)

        pos_text = f"Ln {self.cursor_row + 1}, Col {self.cursor_col + 1}"
        pyxel.text(SCREEN_WIDTH - len(pos_text) * CHAR_WIDTH - PADDING,
                   status_y + 4, pos_text, Colours.TEXT_SECONDARY)

        if self.status_message:
            pyxel.text(PADDING, status_y + 4, self.status_message, Colours.ACCENT)

        # Right-click menu
        self.context_menu.draw()
