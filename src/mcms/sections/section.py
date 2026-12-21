"""The shared section, independent of how it is stored."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from mcms.render.node import RenderNode
from mcms.render.tree import RenderTree


def new_section_tree() -> RenderTree:
    """Return the tree of a new section: an empty container."""
    return RenderTree(root=RenderNode("container"))


@dataclass
class SharedSection:
    """A part of a page edited once and placed on many pages of one site."""

    id: UUID
    site_id: int
    identifier: str
    name: str
    #: What the editor works on.
    draft_tree: RenderTree
    #: What pages show; ``None`` until the section is first published.
    published_tree: RenderTree | None = None
    published_at: datetime | None = None
