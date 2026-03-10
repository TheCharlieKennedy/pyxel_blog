"""Settings persistence for the blog editor."""
import json
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class AppSettings:
    """User preferences that persist between sessions."""
    blog_dir: Optional[str] = None
    assets_dir: Optional[str] = None
    last_open_file: Optional[str] = None
    show_drafts: bool = True

    def to_dict(self) -> dict:
        """Convert settings to dictionary for JSON serialization."""
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'AppSettings':
        """Create settings from dictionary."""
        return cls(
            blog_dir=data.get('blog_dir'),
            assets_dir=data.get('assets_dir'),
            last_open_file=data.get('last_open_file'),
            show_drafts=data.get('show_drafts', True),
        )


class SettingsManager:
    """Handles loading and saving application settings."""

    def __init__(self, settings_file: Path):
        self.settings_file = settings_file
        self.settings = self._load()

    def _load(self) -> AppSettings:
        """Load settings from file, or return defaults."""
        if self.settings_file.exists():
            try:
                data = json.loads(self.settings_file.read_text(encoding='utf-8'))
                return AppSettings.from_dict(data)
            except (json.JSONDecodeError, KeyError):
                pass
        return AppSettings()

    def save(self):
        """Save current settings to file."""
        self.settings_file.write_text(
            json.dumps(self.settings.to_dict(), indent=2),
            encoding='utf-8'
        )

    @property
    def blog_dir(self) -> Optional[Path]:
        """Get blog directory as Path, or None if not set."""
        if self.settings.blog_dir:
            return Path(self.settings.blog_dir)
        return None

    @blog_dir.setter
    def blog_dir(self, path: Optional[Path]):
        """Set blog directory and save."""
        self.settings.blog_dir = str(path) if path else None
        self.save()

    @property
    def assets_dir(self) -> Optional[Path]:
        """Get assets directory as Path, or None if not set."""
        if self.settings.assets_dir:
            return Path(self.settings.assets_dir)
        return None

    @assets_dir.setter
    def assets_dir(self, path: Optional[Path]):
        """Set assets directory and save."""
        self.settings.assets_dir = str(path) if path else None
        self.save()

    def has_directories(self) -> bool:
        """Check if user has configured directories."""
        return self.settings.blog_dir is not None
