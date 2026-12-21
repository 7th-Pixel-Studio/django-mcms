"""
Shared sections: parts of a page edited once and placed on many pages.

Each site has its own sections. A section has a draft, which the editor
changes, and a published version, which pages show. A ``shared_section``
element (in a page or a layout) places one; the renderer shows its published
content (:class:`~mcms.render.protocols.SectionLookup`). A section cannot
hold another, and one that is in use cannot be deleted.
"""

from mcms.sections.exceptions import SectionError, SectionNotFoundError
from mcms.sections.lookup import SiteSections
from mcms.sections.section import SharedSection

__all__ = ["SectionError", "SectionNotFoundError", "SharedSection", "SiteSections"]
