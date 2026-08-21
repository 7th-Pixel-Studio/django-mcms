"""
Tests for MCMS page validation.
"""

import pytest

from mcms_pages import (
    Page,
    PageStatus,
    PageValidationError,
    validate_page,
)

from uuid import UUID
from mcms_render import RenderNode, RenderTree
from mcms_design import Style

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")

def create_root_node() -> RenderNode:
    return RenderNode(
        id=ROOT_ID,
        component_id="container",
        values={
            "id": str(ROOT_ID),
        },
        style=Style(
            properties={
                "display": "flex",
            }
        )
    )


def create_test_tree() -> RenderTree:
    root = create_root_node()

    return RenderTree(
        root=root,
    )

def create_page(render_tree=create_test_tree()) -> Page:
    """
    Create a valid page for use by validation tests.
    """

    return Page(
        identifier="home",
        title="Home",
        slug="home",
        path="/",
        render_tree=render_tree,
    )


def test_valid_page_passes_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that a valid page passes validation.
    """

    page = create_page(render_tree=create_test_tree())

    validate_page(page)


def test_empty_identifier_fails_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that an empty identifier is rejected.
    """

    page = create_page(render_tree=create_test_tree())
    page.identifier = ""

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_empty_title_fails_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that an empty title is rejected.
    """

    page = create_page(render_tree=create_test_tree())
    page.title = ""

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_empty_slug_fails_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that an empty slug is rejected.
    """

    page = create_page(render_tree=create_test_tree())
    page.slug = ""

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_slug_cannot_contain_path_separator(render_tree=create_test_tree()) -> None:
    """
    Verify that a slug cannot contain a path separator.
    """

    page = create_page(render_tree=create_test_tree())
    page.slug = "company/about"

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_path_must_begin_with_slash(render_tree=create_test_tree()) -> None:
    """
    Verify that a page path must be absolute.
    """

    page = create_page(render_tree=create_test_tree())
    page.path = "about"

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_invalid_status_fails_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that an invalid page status is rejected.
    """

    page = create_page(render_tree=create_test_tree())
    page.status = "published"

    with pytest.raises(PageValidationError):
        validate_page(page)


def test_invalid_metadata_key_fails_validation(render_tree=create_test_tree()) -> None:
    """
    Verify that metadata keys must be strings.
    """

    page = create_page(render_tree=create_test_tree())
    page.metadata = {
        1: "invalid",
    }

    with pytest.raises(PageValidationError):
        validate_page(page)