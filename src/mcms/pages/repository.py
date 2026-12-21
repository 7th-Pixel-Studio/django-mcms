"""
Persistence repository for MCMS pages.

The PageRepository is the boundary between the Page domain object and Django's
ORM. Page versions are an implementation detail: callers ask for a page and the
lifecycle status they want.

Every page belongs to a site. Methods that look pages up by identifier or path
take an optional ``site_id``; when it is omitted, ``settings.SITE_ID`` is used
(see :func:`mcms.sites.services.resolve_site_id`).
"""

from __future__ import annotations

from typing import Any
from uuid import UUID, uuid4

from django.db import transaction
from django.utils import timezone

from mcms.pages.enums import PageStatus
from mcms.pages.exceptions import PageRepositoryError
from mcms.pages.mapping import page_model_to_domain
from mcms.pages.models.pages import PageModel, PageVersionModel
from mcms.pages.page import Page
from mcms.pages.validation import validate_page
from mcms.render.protocols import SectionLookup
from mcms.render.serialization import RenderTreeSerializer
from mcms.sites.services import resolve_site_id


def _normalise_path(path: str) -> str:
    """Return ``path`` with a trailing slash, the form pages are stored in."""
    return path if path.endswith("/") else path + "/"


def _search_text(render_tree_json: Any, sections: SectionLookup | None = None) -> str:
    """
    Return the searchable text of a stored tree (see :mod:`mcms.pages.search`).

    With ``sections`` (the site's published shared sections), the text of the
    sections the page places is included.
    """
    from django.apps import apps

    from mcms.pages.search import extract_text

    # Typed as Any: Django's AppConfig does not declare attributes set in ready().
    components_app: Any = apps.get_app_config("mcms_components")
    tree = PageRepository.render_tree_serializer.from_json(str(render_tree_json))
    return extract_text(tree, components_app.component_registry, sections)


class PageRepository:
    """
    Persist and retrieve MCMS pages.

    Each save creates or updates a version row; the newest draft is what the
    editor works on and the published version is what visitors see.
    """

    render_tree_serializer: RenderTreeSerializer = RenderTreeSerializer()

    # --- Reading ------------------------------------------------------------

    def get(
        self,
        *,
        identifier: str,
        status: PageStatus | None,
        site_id: int | None = None,
    ) -> Page:
        """
        Return a page by its identifier.

        Parameters
        ----------
        identifier:
            The page's identifier, unique within its site.
        status:
            Version to return; ``None`` for the newest version of any status.
        site_id:
            The page's site; defaults to ``settings.SITE_ID``.

        Raises
        ------
        PageRepositoryError
            If the page does not exist or has no version with ``status``.
        """
        page_model = PageModel.objects.filter(
            identifier=identifier, site_id=resolve_site_id(site_id)
        ).first()
        if page_model is None:
            raise PageRepositoryError(
                f"No page exists with the identifier {identifier!r}."
            )
        return self._to_domain(page_model, status, f"page {identifier!r}")

    def get_by_path(
        self,
        *,
        path: str,
        status: PageStatus | None,
        site_id: int | None = None,
    ) -> Page:
        """
        Return a page by its URL path.

        Parameters
        ----------
        path:
            The page's absolute path, e.g. ``"/about/"``.
        status:
            Version to return; ``None`` for the newest version of any status.
        site_id:
            The page's site; defaults to ``settings.SITE_ID``.

        Raises
        ------
        PageRepositoryError
            If no page has this path on the site, or it has no version with
            ``status``. Callers serving visitors turn this into a 404.
        """
        page_model = PageModel.objects.filter(
            path=_normalise_path(path), site_id=resolve_site_id(site_id)
        ).first()
        if page_model is None:
            raise PageRepositoryError(f"No page exists with the path {path!r}.")
        return self._to_domain(page_model, status, f"page at {path!r}")

    def get_by_id(self, *, page_id: UUID | str, status: PageStatus | None) -> Page:
        """
        Return a page by its id (ids are unique across all sites).

        Raises
        ------
        PageRepositoryError
            If no page has this id, or it has no version with ``status``.
        """
        page_model = PageModel.objects.filter(id=page_id).first()
        if page_model is None:
            raise PageRepositoryError(f"No page exists with the id {page_id}.")
        return self._to_domain(page_model, status, f"page {page_id}")

    def _to_domain(
        self, page_model: PageModel, status: PageStatus | None, description: str
    ) -> Page:
        """Map a stored page to a Page, raising when the version is missing."""
        page = page_model_to_domain(page_model=page_model, status=status)
        if page is None:
            wanted = f"{status}" if status is not None else "saved"
            raise PageRepositoryError(f"The {description} has no {wanted} version.")
        return page

    # --- Writing ------------------------------------------------------------

    @transaction.atomic
    def create(self, page: Page) -> tuple[Page, PageModel]:
        """
        Store a new page with its first version, a draft.

        The page's ``site_id`` is filled in with the default site when it is
        ``None``.

        Returns
        -------
        tuple[Page, PageModel]
            The page and its stored row.

        Raises
        ------
        PageRepositoryError
            If the page is not a draft.
        PageValidationError
            If the page breaks a domain rule.
        """
        if page.status is not PageStatus.DRAFT:
            raise PageRepositoryError("A new page must be persisted as a draft.")

        validate_page(page)
        page.site_id = resolve_site_id(page.site_id)

        page_model = PageModel.objects.create(
            id=page.id,
            site_id=page.site_id,
            identifier=page.identifier,
            title=page.title,
            slug=page.slug,
            path=_normalise_path(page.path),
            layout=page.layout,
            description=page.description,
            language=page.language,
            noindex=page.noindex,
            access=page.access.to_dict(),
        )

        PageVersionModel.objects.create(
            id=uuid4(),
            page=page_model,
            version_number=1,
            status=PageStatus.DRAFT.value,
            metadata=page.metadata,
            render_tree=self.render_tree_serializer.to_json(page.render_tree),
        )

        return page, page_model

    @transaction.atomic
    def update_version(self, page: Page) -> Page:
        """
        Overwrite the tree of the page's newest version (the editor's draft).

        A page that is not a draft is first saved as a new draft version.

        Raises
        ------
        PageRepositoryError
            If the page does not exist.
        """
        if page.status is not PageStatus.DRAFT:
            self.save_version(page)

        validate_page(page)
        page_model = self._page_model(page.id)

        PageModel.objects.filter(id=page.id).update(layout=page.layout)

        latest_version = (
            PageVersionModel.objects.filter(page=page_model)
            .order_by("-version_number")
            .first()
        )

        if latest_version is not None:
            PageVersionModel.objects.filter(id=latest_version.id).update(
                render_tree=self.render_tree_serializer.to_json(page.render_tree)
            )

        return page

    @transaction.atomic
    def save_version(self, page: Page) -> Page:
        """
        Store the page as a new draft version; older drafts are archived.

        Raises
        ------
        PageRepositoryError
            If the page is not a draft or does not exist.
        """
        if page.status is not PageStatus.DRAFT:
            raise PageRepositoryError("save_version() can only persist draft pages.")

        validate_page(page)
        page_model = self._page_model(page.id)

        PageModel.objects.filter(id=page.id).update(layout=page.layout)

        latest_version = (
            PageVersionModel.objects.filter(page=page_model)
            .order_by("-version_number")
            .first()
        )
        next_version_number = (
            1 if latest_version is None else latest_version.version_number + 1
        )

        PageVersionModel.objects.filter(
            page=page_model, status=PageStatus.DRAFT.value
        ).update(status=PageStatus.ARCHIVED.value)

        PageVersionModel.objects.create(
            id=uuid4(),
            page=page_model,
            version_number=next_version_number,
            status=page.status.value,
            metadata=page.metadata,
            render_tree=self.render_tree_serializer.to_json(page.render_tree),
        )

        return page

    @transaction.atomic
    def publish(
        self, page_id: UUID | str, sections: SectionLookup | None = None
    ) -> Page:
        """
        Publish the page's newest draft.

        ``sections`` (the site's published shared sections) puts their text in
        the page's search text.

        The previously published version is archived, and a new draft copy of
        the published content is created for further editing.

        Returns
        -------
        Page
            The page as published.

        Raises
        ------
        PageRepositoryError
            If the page does not exist.
        ValueError
            If the page has no draft version.
        """
        page_model = self._page_model(page_id)

        draft = (
            PageVersionModel.objects.filter(
                page=page_model, status=PageStatus.DRAFT.value
            )
            .order_by("-version_number")
            .first()
        )
        if draft is None:
            raise ValueError("Cannot publish a page without a draft version.")

        PageVersionModel.objects.filter(
            page=page_model, status=PageStatus.PUBLISHED.value
        ).update(status=PageStatus.ARCHIVED.value)

        draft.published_at = timezone.now()
        draft.status = PageStatus.PUBLISHED.value
        draft.search_text = _search_text(draft.render_tree, sections)
        draft.save(update_fields=["status", "published_at", "search_text"])

        page = self._to_domain(page_model, PageStatus.PUBLISHED, f"page {page_id}")

        # Keep a draft copy of the published content for the editor.
        page.status = PageStatus.DRAFT
        self.save_version(page)
        page.status = PageStatus.PUBLISHED

        return page

    def has_unpublished_changes(self, page_id: UUID | str) -> bool:
        """
        Whether the page's newest draft differs from its published version.

        The editor shows its Publish button only then. A page never published
        has unpublished changes; a page without a draft has none. (Publishing
        keeps a draft copy of the published content, so a draft alone does not
        mean there is anything to publish.)

        Raises
        ------
        PageRepositoryError
            If the page does not exist.
        """
        page_model = self._page_model(page_id)
        versions = PageVersionModel.objects.filter(page=page_model).order_by(
            "-version_number"
        )
        draft = versions.filter(status=PageStatus.DRAFT.value).first()
        if draft is None:
            return False
        published = versions.filter(status=PageStatus.PUBLISHED.value).first()
        if published is None:
            return True
        return bool(
            draft.render_tree != published.render_tree
            or draft.metadata != published.metadata
        )

    @staticmethod
    def _page_model(page_id: UUID | str) -> PageModel:
        """Return the stored page with ``page_id`` or raise PageRepositoryError."""
        page_model = PageModel.objects.filter(id=page_id).first()
        if page_model is None:
            raise PageRepositoryError(f"No page exists with the id {page_id}.")
        return page_model
