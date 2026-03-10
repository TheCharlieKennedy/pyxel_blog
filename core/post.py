"""Blog post model and frontmatter handling."""
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional
import re
import yaml


@dataclass
class Post:
    """Blog post."""
    title: str
    pub_date: date
    content: str
    description: str = ""
    author: str = "Charlie"
    tags: list[str] = field(default_factory=list)
    draft: bool = False
    updated_date: Optional[date] = None
    file_path: Optional[Path] = None

    @property
    def slug(self) -> str:
        """Generate URL-friendly slug from title."""
        slug = self.title.lower()
        slug = re.sub(r'[^a-z0-9\s-]', '', slug)
        slug = re.sub(r'[\s_]+', '-', slug)
        slug = re.sub(r'-+', '-', slug)
        return slug.strip('-')

    @property
    def filename(self) -> str:
        """Generate filename from slug."""
        return f"{self.slug}.md"

    def to_markdown(self) -> str:
        """Convert post to markdown with YAML frontmatter."""
        frontmatter = {
            'title': self.title,
            'pubDate': self.pub_date.isoformat(),
            'author': self.author,
            'tags': self.tags,
            'draft': self.draft,
        }

        if self.description:
            frontmatter['description'] = self.description
        if self.updated_date:
            frontmatter['updatedDate'] = self.updated_date.isoformat()

        yaml_str = yaml.dump(frontmatter, default_flow_style=False, sort_keys=False)
        return f"---\n{yaml_str}---\n\n{self.content}"

    @classmethod
    def from_markdown(cls, content: str, file_path: Optional[Path] = None) -> 'Post':
        """Parse markdown file with YAML frontmatter."""
        match = re.match(r'^---\s*\n(.*?)\n---\s*\n(.*)$', content, re.DOTALL)
        if not match:
            raise ValueError("Invalid markdown format: missing frontmatter")

        frontmatter_str, body = match.groups()
        frontmatter = yaml.safe_load(frontmatter_str)

        return cls(
            title=frontmatter.get('title', 'Untitled'),
            pub_date=date.fromisoformat(str(frontmatter.get('pubDate', date.today()))),
            content=body.strip(),
            description=frontmatter.get('description', ''),
            author=frontmatter.get('author', 'Charlie'),
            tags=frontmatter.get('tags', []),
            draft=frontmatter.get('draft', False),
            updated_date=date.fromisoformat(str(frontmatter['updatedDate']))
                         if frontmatter.get('updatedDate') else None,
            file_path=file_path,
        )

    @classmethod
    def from_file(cls, file_path: Path) -> 'Post':
        """Load post from file."""
        content = file_path.read_text(encoding='utf-8')
        return cls.from_markdown(content, file_path)
