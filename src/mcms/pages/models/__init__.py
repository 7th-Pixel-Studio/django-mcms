"""Database models of ``mcms.pages``: pages and their versions."""

# mcms_pages/models/__init__.py

from mcms.pages.models.pages import PageModel, PageVersionModel

__all__ = [
    "PageModel",
    "PageVersionModel",
]
