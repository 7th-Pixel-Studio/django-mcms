"""
Validation utilities for MCMS pages.

This module contains validation logic concerned with the Page domain
object itself. RenderTree-specific validation remains the responsibility
of mcms_render.
"""

from collections.abc import Mapping

from mcms_pages.page import Page
from mcms_pages.exceptions import PageValidationError


def validate_page(page: Page) -> None:
    """
    Validate an MCMS page.

    Page-level validation covers:

    - identifier;
    - title;
    - slug;
    - path;
    - status;
    - metadata;
    - the page's RenderTree.

    RenderTree validation is delegated to the RenderTree instance.

    Args:
        page:
            Page instance to validate.

    Raises:
        PageValidationError:
            If a page-level invariant is violated.

        ValueError:
            If the underlying RenderTree rejects the page tree.
    """

    _validate_identifier(page)
    _validate_title(page)
    _validate_slug(page)
    _validate_path(page)
    _validate_status(page)
    _validate_metadata(page)

    # RenderTree owns its own structural and component validation.
    page.render_tree.validate()


def _validate_identifier(page: Page) -> None:
    """
    Validate the page identifier.
    """

    if not isinstance(page.identifier, str):
        raise PageValidationError(
            "Page identifier must be a string."
        )

    if not page.identifier.strip():
        raise PageValidationError(
            "Page identifier cannot be empty."
        )


def _validate_title(page: Page) -> None:
    """
    Validate the page title.
    """

    if not isinstance(page.title, str):
        raise PageValidationError(
            "Page title must be a string."
        )

    if not page.title.strip():
        raise PageValidationError(
            "Page title cannot be empty."
        )


def _validate_slug(page: Page) -> None:
    """
    Validate the page slug.

    A slug represents one URL segment and therefore must not contain
    path separators.
    """

    if not isinstance(page.slug, str):
        raise PageValidationError(
            "Page slug must be a string."
        )

    if not page.slug.strip():
        raise PageValidationError(
            "Page slug cannot be empty."
        )

    if "/" in page.slug:
        raise PageValidationError(
            "Page slug cannot contain '/'."
        )

    if "\\" in page.slug:
        raise PageValidationError(
            "Page slug cannot contain '\\'."
        )


def _validate_path(page: Page) -> None:
    """
    Validate the page path.

    A page path must be an absolute URL path beginning with '/'.
    """

    if not isinstance(page.path, str):
        raise PageValidationError(
            "Page path must be a string."
        )

    if not page.path:
        raise PageValidationError(
            "Page path cannot be empty."
        )

    if not page.path.startswith("/"):
        raise PageValidationError(
            "Page path must begin with '/'."
        )


def _validate_status(page: Page) -> None:
    """
    Validate the page status.
    """

    from mcms_pages.enums import PageStatus

    if not isinstance(page.status, PageStatus):
        raise PageValidationError(
            "Page status must be an instance of PageStatus."
        )


def _validate_metadata(page: Page) -> None:
    """
    Validate page metadata.

    Metadata must be a mapping with string keys. Values are intentionally
    unrestricted at this layer because metadata may evolve as the CMS
    grows.
    """

    if not isinstance(page.metadata, Mapping):
        raise PageValidationError(
            "Page metadata must be a mapping."
        )

    for key in page.metadata:
        if not isinstance(key, str):
            raise PageValidationError(
                "Page metadata keys must be strings."
            )