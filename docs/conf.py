"""
Sphinx configuration: builds the Markdown in ``docs/`` into the documentation
site (M11).

Build it (from the repository root)::

    uv sync --group docs
    uv run python -m sphinx -W --keep-going -b html docs docs/_build/html

The pages stay plain Markdown that also reads well on GitHub: MyST reads
them, ``mermaid`` code blocks become diagrams, and links between ``.md``
files (with ``#anchors``) become links between pages. Every version of the
site is published on GitHub Pages in its own folder; ``DOCS_VERSION`` (set
by ``.github/workflows/docs.yml``) says which one this build is.
"""

from __future__ import annotations

import os
import re
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

#: The package version, read from the code (importing it would need Django).
PACKAGE_VERSION = re.search(
    r'__version__: str = "([^"]+)"',
    (ROOT / "src" / "mcms" / "__init__.py").read_text(encoding="utf-8"),
)
release = PACKAGE_VERSION.group(1) if PACKAGE_VERSION else "unknown"
version = release

#: Which published version this build is: a release ("0.2.0") or "dev".
DOCS_VERSION = os.environ.get("DOCS_VERSION", "dev")

#: Where the site is published, and its list of versions.
SITE_URL = "https://7th-pixel-studio.github.io/django-mcms"

project = "django-mcms"
author = "7th Pixel Studio"
copyright = f"{datetime.now(UTC).year}, 7th Pixel Studio"  # noqa: A001

extensions = ["myst_parser", "sphinxcontrib.mermaid"]

root_doc = "index"
source_suffix = {".md": "markdown"}
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

# --- Markdown (MyST) --------------------------------------------------------

#: Headings get GitHub-style anchors, so links like ``design.md#checking-themes``
#: work on the site as they do on GitHub.
myst_heading_anchors = 4
#: ```mermaid blocks (which GitHub also draws) become diagrams.
myst_fence_as_directive = ["mermaid"]
myst_enable_extensions: list[str] = []

# --- HTML -------------------------------------------------------------------

html_theme = "pydata_sphinx_theme"
html_title = f"django-mcms {DOCS_VERSION}"
html_static_path = ["_static"]
html_css_files = ["mcms.css"]
html_show_sourcelink = False
html_theme_options = {
    "github_url": "https://github.com/7th-Pixel-Studio/django-mcms",
    "navbar_end": ["version-switcher", "theme-switcher", "navbar-icon-links"],
    "switcher": {
        "json_url": f"{SITE_URL}/switcher.json",
        "version_match": DOCS_VERSION,
    },
    # Not fetched while building: builds work offline and before the first
    # publication.
    "check_switcher": False,
    "show_version_warning_banner": True,
    "navigation_with_keys": False,
    "use_edit_page_button": False,
}
html_context = {"default_mode": "auto"}
