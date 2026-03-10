"""Image handling for blog posts."""
from pathlib import Path
from typing import Optional
import shutil
import re
import tkinter as tk
from tkinter import filedialog, simpledialog


class ImageHandler:
    """Handles image importing and referencing."""

    SUPPORTED_EXTENSIONS = {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg'}

    def __init__(self, assets_dir: Optional[Path] = None):
        self.assets_dir = assets_dir
        self._tk_root: Optional[tk.Tk] = None

        if self.assets_dir:
            self.assets_dir.mkdir(parents=True, exist_ok=True)

    def _get_tk_root(self) -> tk.Tk:
        """Get or create hidden tkinter root for dialogs."""
        if self._tk_root is None:
            self._tk_root = tk.Tk()
            self._tk_root.withdraw()
        return self._tk_root

    def select_directory(self, title: str = "Select Assets Directory") -> Optional[Path]:
        """Open dialog for user to select assets directory."""
        self._get_tk_root()

        dir_path = filedialog.askdirectory(
            title=title,
            initialdir=self.assets_dir or Path.home()
        )

        if dir_path:
            self.assets_dir = Path(dir_path)
            self.assets_dir.mkdir(parents=True, exist_ok=True)
            return self.assets_dir
        return None

    def is_configured(self) -> bool:
        """Check if an assets directory has been set."""
        return self.assets_dir is not None

    def pick_image(self) -> Optional[Path]:
        """Open file dialog to pick an image."""
        self._get_tk_root()

        filetypes = [
            ("Images", " ".join(f"*{ext}" for ext in self.SUPPORTED_EXTENSIONS)),
            ("All files", "*.*"),
        ]

        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=filetypes
        )

        if file_path:
            return Path(file_path)
        return None

    def prompt_filename(self, suggested: str) -> Optional[str]:
        """Prompt user for filename."""
        self._get_tk_root()

        result = simpledialog.askstring(
            "Image Filename",
            "Enter filename for the image (without extension):",
            initialvalue=suggested
        )
        return result

    def import_image(self, blog_dir: Optional[Path] = None) -> Optional[tuple[Path, str]]:
        """
        Full image import flow:
        1. Pick image file
        2. Prompt for filename
        3. Copy to assets
        4. Return (destination_path, markdown_reference)

        Returns None if cancelled at any step.
        """
        if not self.assets_dir:
            return None

        # Step 1: Pick image
        source_path = self.pick_image()
        if not source_path:
            return None

        # Step 2: Prompt for filename
        suggested_name = self._sanitize_filename(source_path.stem)
        new_name = self.prompt_filename(suggested_name)
        if not new_name:
            return None

        new_name = self._sanitize_filename(new_name)
        extension = source_path.suffix.lower()

        # Step 3: Copy to assets
        dest_filename = f"{new_name}{extension}"
        dest_path = self.assets_dir / dest_filename

        # Handle name conflicts
        counter = 1
        while dest_path.exists():
            dest_path = self.assets_dir / f"{new_name}-{counter}{extension}"
            counter += 1

        shutil.copy2(source_path, dest_path)

        # Step 4: Generate markdown reference
        markdown_ref = self._generate_markdown_image(new_name, dest_path, blog_dir)

        return (dest_path, markdown_ref)

    def _sanitize_filename(self, name: str) -> str:
        """Sanitize filename to be URL/filesystem safe."""
        name = name.lower()
        name = re.sub(r'[^a-z0-9\s-]', '', name)
        name = re.sub(r'[\s_]+', '-', name)
        name = re.sub(r'-+', '-', name)
        return name.strip('-')

    def _generate_markdown_image(
        self,
        alt: str,
        image_path: Path,
        blog_dir: Optional[Path]
    ) -> str:
        """Generate markdown image reference."""
        # Try to create relative path from blog_dir to image
        if blog_dir:
            try:
                relative = image_path.relative_to(blog_dir.parent)
                return f"![{alt}]({relative.as_posix()})"
            except ValueError:
                pass

        # Fallback to just the filename to stop it crashing
        return f"![{alt}]({image_path.name})"

    def list_images(self) -> list[Path]:
        """List all images in assets directory."""
        if not self.assets_dir:
            return []

        images = []
        for ext in self.SUPPORTED_EXTENSIONS:
            images.extend(self.assets_dir.glob(f"*{ext}"))
        return sorted(images)
