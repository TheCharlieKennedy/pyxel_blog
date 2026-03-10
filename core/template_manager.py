"""Post template manager."""
from pathlib import Path
from datetime import date

from editor.config import TEMPLATES_DIR, DEFAULT_AUTHOR


class TemplateManager:
    """Manages templates for posts."""

    def __init__(self, templates_dir: Path = TEMPLATES_DIR):
        self.templates_dir = templates_dir
        self.templates_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_default_templates()

    def _ensure_default_templates(self):
        """Create the default templates if they don't exist."""
        default = self.templates_dir / "default.md"
        if not default.exists():
            default.write_text(self._get_default_template(), encoding='utf-8')

        tutorial = self.templates_dir / "tutorial.md"
        if not tutorial.exists():
            tutorial.write_text(self._get_tutorial_template(), encoding='utf-8')

        project = self.templates_dir / "project-update.md"
        if not project.exists():
            project.write_text(self._get_project_template(), encoding='utf-8')

    def _get_default_template(self) -> str:
        return f"""---
title: 'New Post'
pubDate: {{{{DATE}}}}
description: ''
author: '{DEFAULT_AUTHOR}'
tags: []
draft: true
---

# {{{{TITLE}}}}

Your content here...
"""

    def _get_tutorial_template(self) -> str:
        return f"""---
title: 'Tutorial: Topic'
pubDate: {{{{DATE}}}}
description: 'Learning how to...'
author: '{DEFAULT_AUTHOR}'
tags: ["tutorial"]
draft: true
---

# {{{{TITLE}}}}

## Introduction

Brief overview of what this tutorial covers.

## Prerequisites

- Requirement 1
- Requirement 2

## Step 1: Getting Started

Details...

## Step 2: Implementation

Details...

## Conclusion

Summary and next steps.
"""

    def _get_project_template(self) -> str:
        return f"""---
title: 'Project Update: Name'
pubDate: {{{{DATE}}}}
description: 'Updates on...'
author: '{DEFAULT_AUTHOR}'
tags: ["project", "update"]
draft: true
---

# {{{{TITLE}}}}

## What's New

Recent changes and additions.

## Challenges

Problems encountered and how they were solved.

## Next Steps

What's coming next.
"""

    def list_templates(self) -> list[str]:
        """List available template names."""
        return [f.stem for f in self.templates_dir.glob("*.md")]

    def get_template(self, name: str) -> str:
        """Get template content with placeholders filled."""
        template_path = self.templates_dir / f"{name}.md"
        if not template_path.exists():
            template_path = self.templates_dir / "default.md"

        content = template_path.read_text(encoding='utf-8')
        content = content.replace("{{DATE}}", date.today().isoformat())
        content = content.replace("{{TITLE}}", "New Post")
        return content

    def save_as_template(self, name: str, content: str):
        """Save content as a new template."""
        today = date.today().isoformat()
        content = content.replace(today, "{{DATE}}")

        template_path = self.templates_dir / f"{name}.md"
        template_path.write_text(content, encoding='utf-8')
