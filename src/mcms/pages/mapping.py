"""
Conversion from stored page rows to the Page domain object.

Kept separate from the repository so the repository reads as a list of
operations and this module holds the one place where rows become Pages.
"""

from __future__ import annotations

from mcms.core.access import PageAccess
from mcms.pages.enums import PageStatus
from mcms.pages.models.pages import PageModel
from mcms.pages.page import Page
from mcms.render.serialization import RenderTreeSerializer

#: Shared serializer; it holds no per-call state.
_serializer: RenderTreeSerializer = RenderTreeSerializer()


def page_model_to_domain(
    page_model: PageModel, status: PageStatus | None = PageStatus.DRAFT
) -> Page | None:
    """
    Build a Page from a stored page and one of its versions.

    Parameters
    ----------
    page_model:
        The stored page.
    status:
        Use the newest version with this status. ``None`` means the newest
        version whatever its status.

    Returns
    -------
    Page or None
        The page, or ``None`` when it has no version with ``status``.
    """
    versions = page_model.versions.order_by("-version_number")

    if status is not None:
        # QuerySets are immutable: filter() returns a new one, which must be kept.
        # (Discarding it served the latest draft when the published version was
        # asked for, so unpublished edits were visible on the public site.)
        versions = versions.filter(status=status.value)

    version = versions.first()

    if version is None:
        return None

    return Page(
        id=page_model.id,
        identifier=page_model.identifier,
        title=page_model.title,
        slug=page_model.slug,
        path=page_model.path,
        status=PageStatus(version.status),
        metadata=dict(version.metadata),
        render_tree=_serializer.from_json(version.render_tree),
        layout=page_model.layout,
        site_id=page_model.site_id,
        description=page_model.description,
        language=page_model.language,
        noindex=page_model.noindex,
        access=PageAccess.read(page_model.access),
    )
