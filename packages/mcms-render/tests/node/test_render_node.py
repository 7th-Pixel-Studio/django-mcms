"""
Tests for RenderNode.
"""

from uuid import UUID

import pytest

from mcms_render.exceptions import (
    RenderNodeValidationError,
)
from mcms_render.node import RenderNode
from mcms_design import Style


def test_render_node_generates_persistent_uuid() -> None:
    node = RenderNode(
        component_id="button",
    )

    assert isinstance(node.id, UUID)


def test_render_node_uses_uuid_as_component_id() -> None:
    node = RenderNode(
        component_id="button",
    )

    assert node.values["id"] == str(node.id)


def test_render_node_preserves_matching_component_id() -> None:
    node_id = UUID("550e8400-e29b-41d4-a716-446655440000")

    node = RenderNode(
        id=node_id,
        component_id="button",
        values={
            "id": str(node_id),
        },
    )

    assert node.id == node_id
    assert node.values["id"] == str(node_id)


def test_render_node_rejects_mismatched_component_id() -> None:
    node_id = UUID("550e8400-e29b-41d4-a716-446655440000")

    with pytest.raises(RenderNodeValidationError):
        RenderNode(
            id=node_id,
            component_id="button",
            values={
                "id": "different-id",
            },
        )

def test_render_none_rejects_invalid_style_and_id():
    with pytest.raises(RenderNodeValidationError):
        RenderNode(
            id="invalid-id",
            component_id="container",
            values={
                "id": "invalid-id",
            },
            style=Style(
                properties={
                    "display": "flex"
                }
            )
        )
