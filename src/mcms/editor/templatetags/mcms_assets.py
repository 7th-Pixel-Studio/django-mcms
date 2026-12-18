"""
Static files of the editor, with a version that changes with their content.

Browsers keep static files without asking again: the development server sends
no cache headers, and production servers usually send long ones. After an
upgrade, a browser could then run new HTML with old scripts (C51: the file
picker read its URLs from ``picker.html`` while a cached ``picker.js`` still
expected them from its caller, so it requested ``…/undefined``).

- ``{% mcms_asset "path" %}`` is ``{% static "path" %}`` plus ``?v=<hash>`` of
  the file's content.
- ``{% mcms_import_map %}`` maps every editor module to its versioned URL.
  The editor's ES modules import each other by relative paths, which a query
  string on the entry module does not reach; an import map does.
"""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path

from django import template
from django.contrib.staticfiles import finders
from django.templatetags.static import PrefixNode, static
from django.utils.safestring import SafeString, mark_safe

register = template.Library()

#: Length of the content hash in URLs.
HASH_LENGTH = 12

#: The editor's own static folder (mcms/editor/static/).
EDITOR_STATIC = Path(__file__).resolve().parent.parent / "static"

#: Folders of ES modules, relative to the editor's static folder.
MODULE_FOLDERS = ("mcms_editor",)


@lru_cache(maxsize=512)
def _hash(path: str, modified: int, size: int) -> str:
    """Return the content hash of a file (cached until it changes)."""
    with open(path, "rb") as file:
        return hashlib.sha256(file.read()).hexdigest()[:HASH_LENGTH]


def content_version(file: Path) -> str:
    """Return a short hash of ``file``'s content."""
    stat = file.stat()
    return _hash(str(file), stat.st_mtime_ns, stat.st_size)


def versioned_url(path: str) -> str:
    """Return the static URL of ``path`` with its content version."""
    url = static(path)
    found = finders.find(path)
    if not isinstance(found, str):
        # Not found by the finders (e.g. only in STATIC_ROOT): unversioned.
        return url
    separator = "&" if "?" in url else "?"
    return f"{url}{separator}v={content_version(Path(found))}"


@register.simple_tag
def mcms_asset(path: str) -> str:
    """Return ``{% static path %}`` with a version that follows its content."""
    return versioned_url(path)


def import_map() -> dict[str, dict[str, str]]:
    """Return the import map of the editor's modules."""
    # STATIC_URL as templates see it (with SCRIPT_NAME when the site is not
    # at the domain's root).
    static_url = PrefixNode.handle_simple("STATIC_URL")
    imports: dict[str, str] = {}
    for folder in MODULE_FOLDERS:
        for file in sorted((EDITOR_STATIC / folder).rglob("*.js")):
            path = file.relative_to(EDITOR_STATIC).as_posix()
            # A module's relative imports resolve to the plain static URL
            # (STATIC_URL + path); map that to the versioned URL.
            imports[f"{static_url}{path}"] = versioned_url(path)
    return {"imports": imports}


@register.simple_tag
def mcms_import_map() -> SafeString:
    """Return a ``<script type="importmap">`` for the editor's modules."""
    data = json.dumps(import_map(), indent=1).replace("</", "<\\/")
    return mark_safe(f'<script type="importmap">\n{data}\n</script>')
