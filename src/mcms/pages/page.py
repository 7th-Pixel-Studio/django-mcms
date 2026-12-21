"""
Page domain object.

This module defines the core in-memory representation of an MCMS page.

A Page owns exactly one RenderTree. The tree is responsible for all
component-tree operations, while Page is responsible for page identity,
routing, lifecycle state, metadata, and page-level cloning.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from uuid import UUID, uuid4

from mcms.core.access import OPEN_PAGE, PageAccess
from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import InvalidPageStateTransition
from mcms.render.tree import RenderTree


@dataclass(slots=True)
class Page:
    """
    Represents an MCMS page.

    A page is a routable composition backed by exactly one RenderTree.

    Page deliberately does not expose RenderTree operations such as
    add_child(), remove(), insert_tree(), or move(). Those operations
    belong exclusively to RenderTree.

    Attributes

    ----------
        identifier:
            Stable unique identifier for the page within the CMS.

        title:
            Human-readable title of the page.

        slug:
            URL segment representing the page.

        path:
            Complete routable path for the page.

        render_tree:
            The single RenderTree that represents the page's content
            and component structure.

        status:
            Current lifecycle state of the page.

        metadata:
            Additional page-level metadata that does not belong to the
            RenderTree itself.

        id:
            Unique runtime identifier for this Page instance.

        layout:
            Identifier of the layout the page is shown in, if any.

        site_id:
            Id of the Django ``Site`` the page belongs to. ``None`` means the
            default site (``settings.SITE_ID``) when the page is stored.

        description:
            Meta description for search engines.

        language:
            BCP 47 language tag; empty means the site's ``LANGUAGE_CODE``.

        noindex:
            Ask search engines not to index the page; leave it out of the sitemap.

        access:
            Who may see the page, and what the others get
            (:class:`~mcms.core.access.PageAccess`); everyone by default.
    """

    identifier: str
    title: str
    slug: str
    path: str
    render_tree: RenderTree
    status: PageStatus = PageStatus.DRAFT
    metadata: dict[str, object] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)

    layout: str | None = None
    site_id: int | None = None
    description: str = ""
    language: str = ""
    noindex: bool = False
    access: PageAccess = OPEN_PAGE

    def clone(self) -> Page:
        """
        Create an independent clone of this page.

        The cloned page receives:

        - a new page ID;
        - a new identifier;
        - a cloned RenderTree with new RenderNode IDs;
        - a deep copy of metadata;
        - the same layout and site;
        - draft status.

        Routing information is copied as a starting point, but the
        identifier, slug, and path are intentionally not automatically
        altered here. A higher-level page creation or persistence layer
        can assign unique routing information when the clone is saved.

        Returns

        -------
            A new Page instance independent from the original page.
        """

        return Page(
            identifier=str(uuid4()),
            title=self.title,
            slug=self.slug,
            path=self.path,
            render_tree=self.render_tree.clone(),
            status=PageStatus.DRAFT,
            metadata=deepcopy(self.metadata),
            layout=self.layout,
            site_id=self.site_id,
            description=self.description,
            language=self.language,
            noindex=self.noindex,
            access=self.access,
        )

    def publish(self) -> None:
        """
        Publish the page.

        A page can only be published when it is currently a draft.

        Raises

        ------
            InvalidPageStateTransition:
                If the page is not currently a draft.
        """

        if self.status is not PageStatus.DRAFT:
            raise InvalidPageStateTransition("Only draft pages can be published.")

        self.status = PageStatus.PUBLISHED

    def unpublish(self) -> None:
        """
        Return a published page to draft status.

        Raises

        ------
            InvalidPageStateTransition:
                If the page is not currently published.
        """

        if self.status is not PageStatus.PUBLISHED:
            raise InvalidPageStateTransition("Only published pages can be unpublished.")

        self.status = PageStatus.DRAFT

    def archive(self) -> None:
        """
        Archive a published page.

        Raises

        ------
            InvalidPageStateTransition:
                If the page is not currently published.
        """

        if self.status is not PageStatus.PUBLISHED:
            raise InvalidPageStateTransition("Only published pages can be archived.")

        self.status = PageStatus.ARCHIVED

    def restore(self) -> None:
        """
        Restore an archived page to draft status.

        Raises

        ------
            InvalidPageStateTransition:
                If the page is not currently archived.
        """

        if self.status is not PageStatus.ARCHIVED:
            raise InvalidPageStateTransition("Only archived pages can be restored.")

        self.status = PageStatus.DRAFT
