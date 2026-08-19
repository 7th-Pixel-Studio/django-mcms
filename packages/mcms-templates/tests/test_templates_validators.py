"""
Unit tests for MCMS template validation.
"""

import pytest

from mcms_templates import (
    TemplateDefinition,
    TemplateKind,
    TemplateValidationError,
    validate_template,
)

from mcms_render import RenderTree, RenderNode

def generate_render_tree():
    heading_node = RenderNode(
        component_id="heading",
        values={
            "level": 1,
            "content": "Welcome to MCMS",
        },
    )

    root_node = RenderNode(
        component_id="container",
    )

    tree = RenderTree(
        root=root_node
    )

    tree.add_child(root_node.id, heading_node)
    return tree


def test_validate_template_accepts_valid_template() -> None:
    """Verify that a valid template passes validation."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    validate_template(template)


def test_validate_template_rejects_empty_identifier() -> None:
    """Verify that an empty identifier is rejected."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(TemplateValidationError):
        validate_template(template)


def test_validate_template_rejects_whitespace_identifier() -> None:
    """Verify that a whitespace-only identifier is rejected."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="   ",
        name="Hero",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(TemplateValidationError):
        validate_template(template)


def test_validate_template_rejects_empty_name() -> None:
    """Verify that an empty name is rejected."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(TemplateValidationError):
        validate_template(template)


def test_validate_template_rejects_whitespace_name() -> None:
    """Verify that a whitespace-only name is rejected."""
    render_tree = generate_render_tree()
    template = TemplateDefinition(
        identifier="hero",
        name="   ",
        kind=TemplateKind.SECTION,
        tree=render_tree,
    )

    with pytest.raises(TemplateValidationError):
        validate_template(template)