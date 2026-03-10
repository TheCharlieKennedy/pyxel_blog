from pathlib import Path

# ===========================================
# APP PATHS
# ===========================================
APP_DIR = Path(__file__).parent.parent  # blog_editor folder
TEMPLATES_DIR = APP_DIR / "templates"
SETTINGS_FILE = APP_DIR / "settings.json"

# ===========================================
# PYXEL SETTINGS
# ===========================================
SCREEN_WIDTH = 480
SCREEN_HEIGHT = 360
TITLE = "Blog Editor"
FPS = 30

# ===========================================
# COLOUR PALETTE (Pyxel defaults)
# ===========================================
class Colours:
    BLACK = 0
    DARK_BLUE = 1
    DARK_PURPLE = 2
    DARK_GREEN = 3
    BROWN = 4
    DARK_GRAY = 5
    LIGHT_GRAY = 6
    WHITE = 7
    RED = 8
    ORANGE = 9
    YELLOW = 10
    GREEN = 11
    BLUE = 12
    INDIGO = 13
    PINK = 14
    PEACH = 15

    # Semantic colors
    BG_PRIMARY = DARK_BLUE
    BG_SECONDARY = DARK_PURPLE
    TEXT_PRIMARY = WHITE
    TEXT_SECONDARY = LIGHT_GRAY
    ACCENT = BLUE
    ACCENT_HOVER = INDIGO
    ERROR = RED
    SUCCESS = GREEN
    BORDER = DARK_GRAY

# ===========================================
# UI SETTINGS
# ===========================================
CHAR_WIDTH = 4
CHAR_HEIGHT = 6
LINE_HEIGHT = 8
PADDING = 4
BUTTON_HEIGHT = 12
INPUT_HEIGHT = 10
CONTEXT_MENU_WIDTH = 100

# ===========================================
# EDITOR SETTINGS
# ===========================================
MAX_LINE_LENGTH = 80
VISIBLE_LINES = 35
TAB_SIZE = 2
CURSOR_BLINK_RATE = 30

# ===========================================
# BLOG POST DEFAULTS
# ===========================================
DEFAULT_AUTHOR = "Charlie"
