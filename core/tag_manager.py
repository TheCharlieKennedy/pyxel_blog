"""Tag management and suggestions."""
from collections import Counter

from .file_manager import FileManager


class TagManager:
    """Manages tags across all blog posts."""

    def __init__(self, file_manager: FileManager):
        self.file_manager = file_manager
        self._tag_cache: Counter[str] = Counter()
        self._cache_valid = False

    def refresh_cache(self):
        """Rebuild tag cache from all posts."""
        self._tag_cache.clear()
        for post in self.file_manager.list_posts():
            for tag in post.tags:
                self._tag_cache[tag.lower()] += 1
        self._cache_valid = True

    def get_all_tags(self) -> list[str]:
        """Get all unique tags, sorted by frequency."""
        if not self._cache_valid:
            self.refresh_cache()
        return [tag for tag, _ in self._tag_cache.most_common()]

    def suggest_tags(self, partial: str, limit: int = 5) -> list[str]:
        """Suggest tags based on partial input."""
        if not self._cache_valid:
            self.refresh_cache()

        partial = partial.lower().strip()
        if not partial:
            return self.get_all_tags()[:limit]

        matches = [
            tag for tag in self._tag_cache
            if tag.startswith(partial) or partial in tag
        ]
        # Sort by relevance (prioritise: "Post starts with", rather than "Post contains") then frequency
        matches.sort(key=lambda t: (not t.startswith(partial), -self._tag_cache[t]))
        return matches[:limit]

    def invalidate_cache(self):
        """Mark cache as needing refresh."""
        self._cache_valid = False
