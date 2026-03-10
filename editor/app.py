"""Main Pyxel application."""
import pyxel

from editor.config import SCREEN_WIDTH, SCREEN_HEIGHT, TITLE, FPS, SETTINGS_FILE
from core.settings import SettingsManager
from core.file_manager import FileManager
from core.image_handler import ImageHandler
from core.tag_manager import TagManager
from core.template_manager import TemplateManager
from core.post import Post
from ui.screens import PostListScreen, EditorScreen, TemplateSelectScreen
from preview.server import start_server, set_preview_content, open_preview


class BlogEditorApp:
    """Main application class."""

    def __init__(self):
        # Load settings
        self.settings = SettingsManager(SETTINGS_FILE)

        # Initialize managers (directories may be None initially)
        self.file_manager = FileManager(self.settings.blog_dir)
        self.image_handler = ImageHandler(self.settings.assets_dir)
        self.tag_manager = TagManager(self.file_manager)
        self.template_manager = TemplateManager()

        # Initialize Pyxel
        pyxel.init(SCREEN_WIDTH, SCREEN_HEIGHT, title=TITLE, fps=FPS)
        pyxel.mouse(True)

        # Screen management
        self.current_screen = None
        self.screen_stack = []
        self._show_drafts = True

        # Check if we need to prompt for directories
        if not self.settings.has_directories():
            self._select_blog_directory()

        # Start with post list
        self._show_post_list()

        # Start preview server
        self.preview_port = 5000
        start_server(self.preview_port)

        # Run the app
        pyxel.run(self.update, self.draw)

    def _select_blog_directory(self):
        """Prompt user to select blog directory and then auto-configure assets."""
        # Select directory
        blog_dir = self.file_manager.select_directory("Select Blog Posts Directory")
        if blog_dir:
            self.settings.blog_dir = blog_dir
            self.file_manager.blog_dir = blog_dir
            # Automatically set up assets directory as sibling to blog directory
            assets_dir = blog_dir.parent / "assets"
            assets_dir.mkdir(parents=True, exist_ok=True)
            self.settings.assets_dir = assets_dir
            self.image_handler.assets_dir = assets_dir

    def _prompt_for_directories(self):
        """Prompt user to select blog and assets directories."""
        # Select blog directory
        blog_dir = self.file_manager.select_directory("Select Blog Posts Directory")
        if blog_dir:
            self.settings.blog_dir = blog_dir
            self.file_manager.blog_dir = blog_dir

        # Select assets directory (optional)
        assets_dir = self.image_handler.select_directory("Select Assets Directory (for images)")
        if assets_dir:
            self.settings.assets_dir = assets_dir
            self.image_handler.assets_dir = assets_dir

    def _show_post_list(self):
        """Show the post list screen."""
        posts = self.file_manager.list_posts(include_drafts=self._show_drafts)
        self.current_screen = PostListScreen(posts)

    def _show_editor(self, post: Post = None, template: str = None):
        """Show the editor screen."""
        if post is None and template:
            content = self.template_manager.get_template(template)
            post = Post.from_markdown(content)
        self.current_screen = EditorScreen(post)

    def _show_template_select(self):
        """Show template selection dialog."""
        templates = self.template_manager.list_templates()
        self.screen_stack.append(self.current_screen)
        self.current_screen = TemplateSelectScreen(templates)

    def update(self):
        """Main update loop."""
        # Ctrl+Q to quit
        if pyxel.btnp(pyxel.KEY_Q) and pyxel.btn(pyxel.KEY_LCTRL):
            pyxel.quit()

        # Ctrl+O to open different directory
        if pyxel.btnp(pyxel.KEY_O) and pyxel.btn(pyxel.KEY_LCTRL):
            self._select_blog_directory()
            self._show_post_list()
            return

        result = self.current_screen.update()
        if result is None:
            return

        action = result.get("action")

        # Post list actions
        if action == "new":
            self._show_template_select()
        elif action == "edit":
            self._show_editor(result["post"])
        elif action == "delete":
            post = result["post"]
            if self.file_manager.delete_post(post):
                self._show_post_list()
        elif action == "refresh":
            self._show_post_list()
        elif action == "toggle_drafts":
            self._show_drafts = result["show"]
            self._show_post_list()
        
        # Directory actions
        elif action == "change_directory"
            self._select_blog_directory()
            self._show_post_list()

        # Editor actions
        elif action == "back":
            self._show_post_list()
        elif action == "save":
            post = result["post"]
            self.file_manager.save_post(post)
            self.tag_manager.invalidate_cache()
            if hasattr(self.current_screen, 'set_status'):
                self.current_screen.set_status("Saved!")
        elif action == "preview":
            post = result["post"]
            set_preview_content(post.title, post.content)
            open_preview(self.preview_port)
        elif action == "insert_image":
            result_img = self.image_handler.import_image(self.file_manager.blog_dir)
            if result_img:
                _, markdown_ref = result_img
                callback = result.get("callback")
                if callback:
                    callback(markdown_ref)
                if hasattr(self.current_screen, 'set_status'):
                    self.current_screen.set_status("Image inserted!")

        # Template selection actions
        elif action == "select":
            template = result["template"]
            if self.screen_stack:
                self.current_screen = self.screen_stack.pop()
            self._show_editor(template=template)
        elif action == "cancel":
            if self.screen_stack:
                self.current_screen = self.screen_stack.pop()

    def draw(self):
        """Main draw loop."""
        self.current_screen.draw()
