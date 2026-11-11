"""
Mapping functions between MCMS page domain objects and Django models.

The domain Page object must remain independent of Django. This module
therefore acts as the explicit boundary between the domain and
persistence layers.
"""

from mcms_pages.page import Page
from mcms_pages.enums import PageStatus
from mcms_pages.models.pages import PageModel
from mcms_render.serialization import RenderTreeSerializer


def page_model_to_domain(
    page_model: PageModel,
    status: PageStatus = PageStatus.DRAFT
) -> Page | None:
    """
    Reconstruct a Page domain object from a persisted page.

    The latest draft version is preferred when one exists. Otherwise,
    the current published version is used.

    Args:
        page_model:
            Persisted PageModel instance.

    Returns:
        Reconstructed Page domain object.

    Raises:
        ValueError:
            If the page does not have either a draft or published
            version.
    """
    version = (
        page_model.versions
        .order_by("-version_number")
    )

    if status:
        version.filter(status=status.value)

    version = version.first()

    if version is None:
        return None

    return Page(
        id=page_model.id,
        identifier=page_model.identifier,
        title=page_model.title,
        slug=page_model.slug,
        path=page_model.path,
        status=PageStatus(version.status),
        metadata=version.metadata,
        render_tree=RenderTreeSerializer().from_json(
            version.render_tree,
        ),
        layout=page_model.layout
    )