"""Blog post list screen."""
import pyxel

from editor.config import Colours, SCREEN_WIDTH, SCREEN_HEIGHT, PADDING
from ui.components import Button, ScrollableList
from core.post import Post
from .base import Screen


class PostListScreen(Screen):
    """Screen showing list of all posts."""

    def __init__(self, posts: list[Post]):
        self.posts = posts
        self.list = ScrollableList(PADDING, 30, SCREEN_WIDTH - PADDING * 2,
                                   SCREEN_HEIGHT - 80)
        self._refresh_list()

        self.new_btn = Button(PADDING, SCREEN_HEIGHT - 40, "New Post", 70)
        self.edit_btn = Button(PADDING + 80, SCREEN_HEIGHT - 40, "Edit", 50)
        self.delete_btn = Button(PADDING + 140, SCREEN_HEIGHT - 40, "Delete", 60)
        self.refresh_btn = Button(SCREEN_WIDTH - PADDING - 60, SCREEN_HEIGHT - 40,
                                  "Refresh", 60)

        self.show_drafts = True
        self.drafts_btn = Button(SCREEN_WIDTH - PADDING - 80, 10, "Drafts: ON", 80)

    def _refresh_list(self):
        """Refresh the post list."""
        items = []
        for post in self.posts:
            prefix = "[DRAFT] " if post.draft else ""
            items.append(f"{prefix}{post.title} ({post.pub_date})")
        self.list.set_items(items)

    def set_posts(self, posts: list[Post]):
        """Update posts list."""
        self.posts = posts
        self._refresh_list()

    def update(self) -> dict | None:
        """Update screen. Returns action dict or None."""
        selected = self.list.update()
        if selected is not None:
            return {"action": "edit", "post": self.posts[selected]}

        if self.new_btn.update():
            return {"action": "new"}

        if self.edit_btn.update() and self.list.selected_index >= 0:
            return {"action": "edit", "post": self.posts[self.list.selected_index]}

        if self.delete_btn.update() and self.list.selected_index >= 0:
            return {"action": "delete", "post": self.posts[self.list.selected_index]}

        if self.refresh_btn.update():
            return {"action": "refresh"}

        if self.drafts_btn.update():
            self.show_drafts = not self.show_drafts
            self.drafts_btn.text = f"Drafts: {'ON' if self.show_drafts else 'OFF'}"
            return {"action": "toggle_drafts", "show": self.show_drafts}

        return None

    def draw(self):
        """Draw the blog post list screen."""
        pyxel.cls(Colours.BG_PRIMARY)

        pyxel.text(PADDING, 10, "Blog Posts", Colours.ACCENT)
        pyxel.text(PADDING, 20, f"{len(self.posts)} posts", Colours.TEXT_SECONDARY)

        self.list.draw()

        self.new_btn.draw()
        self.edit_btn.draw()
        self.delete_btn.draw()
        self.refresh_btn.draw()
        self.drafts_btn.draw()
