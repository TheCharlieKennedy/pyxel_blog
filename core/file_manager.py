"""File operations for blog posts."""
from pathlib import Path
from typing import Optional
import tkinter as tk
from tkinter import filedialog

from .post import Post


class FileManager:
    """Handles reading/writing blog posts."""

    def __init__(self, blog_dir: Optional[Path] = None):
        self.blog_dir = blog_dir
        self._tk_root: Optional[tk.Tk] = None

        if self.blog_dir:
            self.blog_dir.mkdir(parents=True, exist_ok=True)

    def _get_tk_root(self) -> tk.Tk:
        """Get or create hidden tkinter root for dialogs."""
        if self._tk_root is None:
            self._tk_root = tk.Tk()
            self._tk_root.withdraw()
        return self._tk_root

    def select_directory(self, title: str = "Select Blog Directory") -> Optional[Path]:
        """Open dialog for user to select a directory."""
        self._get_tk_root()

        dir_path = filedialog.askdirectory(
            title=title,
            initialdir=self.blog_dir or Path.home()
        )

        if dir_path:
            self.blog_dir = Path(dir_path)
            return self.blog_dir
        return None

    def is_configured(self) -> bool:
        """Check if a blog directory has been set."""
        return self.blog_dir is not None

    def list_posts(self, include_drafts: bool = True) -> list[Post]:
        """List all blog posts in the directory."""
        if not self.blog_dir:
            return []

        posts = []
        for file_path in self.blog_dir.glob("*.md"):
            try:
                post = Post.from_file(file_path)
                if include_drafts or not post.draft:
                    posts.append(post)
            except Exception as e:
                print(f"Error loading {file_path}: {e}")

        posts.sort(key=lambda p: p.pub_date, reverse=True)
        return posts

    def save_post(self, post: Post) -> Path:
        """Save post to file. Returns the file path."""
        if not self.blog_dir:
            raise ValueError("No blog directory configured")

        if post.file_path:
            file_path = post.file_path
        else:
            file_path = self.blog_dir / post.filename
            # Avoid overwriting existing files
            counter = 1
            while file_path.exists():
                file_path = self.blog_dir / f"{post.slug}-{counter}.md"
                counter += 1
            post.file_path = file_path

        file_path.write_text(post.to_markdown(), encoding='utf-8')
        return file_path

    def delete_post(self, post: Post) -> bool:
        """Delete a post file."""
        if post.file_path and post.file_path.exists():
            post.file_path.unlink()
            return True
        return False

    def get_post(self, filename: str) -> Optional[Post]:
        """Get a specific post by filename."""
        if not self.blog_dir:
            return None

        file_path = self.blog_dir / filename
        if file_path.exists():
            return Post.from_file(file_path)
        return None
