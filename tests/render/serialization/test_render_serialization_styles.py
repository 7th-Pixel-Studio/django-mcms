"""
Node styles survive a save and load (M2).

Before M2, nested state styles came back as plain dicts (so the CSS compiler
failed on them), and ``effects``, ``animations``, ``extends`` and ``responsive``
were lost or read from the wrong place.
"""

from __future__ import annotations

import pytest

from mcms.data.contexts.base import DataContext, DataContextType
from mcms.design.styles.style import Style
from mcms.render.exceptions import InvalidRenderTreeDataError
from mcms.render.node import RenderNode
from mcms.render.serialization import RenderTreeSerializer
from mcms.render.tree import RenderTree

FULL_STYLE = Style(
    properties={"color": "--color-text--"},
    states={"hover": Style(properties={"color": "--color-accent--"})},
    responsive={"mobile": Style(properties={"padding": "--space-sm--"})},
    effects=("shadow-md",),
    animations=("fade-in",),
    extends="card",
)


def _round_trip(style: Style) -> Style | None:
    tree = RenderTree(root=RenderNode("container", style=style))
    serializer = RenderTreeSerializer()
    return serializer.from_json(serializer.to_json(tree)).root.style


def test_every_part_of_a_style_survives_a_round_trip() -> None:
    assert _round_trip(FULL_STYLE) == FULL_STYLE


def test_nested_styles_come_back_as_styles() -> None:
    restored = _round_trip(FULL_STYLE)

    assert restored is not None
    assert isinstance(restored.states["hover"], Style)
    assert isinstance(restored.responsive["mobile"], Style)


def test_empty_style_parts_are_left_out_of_the_json() -> None:
    data = RenderTreeSerializer().serialize_style(Style(properties={"color": "red"}))

    assert data == {"properties": {"color": "red"}}


def test_deserialize_style_returns_none_for_an_empty_style() -> None:
    assert RenderTreeSerializer().deserialize_style({}) is None


@pytest.mark.parametrize(
    "data",
    [
        {"properties": ["color"]},
        {"states": {"hover": "red"}},
        {"responsive": "mobile"},
    ],
)
def test_badly_shaped_styles_are_rejected(data: dict[str, object]) -> None:
    with pytest.raises(InvalidRenderTreeDataError):
        RenderTreeSerializer().deserialize_style(data)


def test_data_context_without_a_query_is_accepted() -> None:
    context = RenderTreeSerializer().deserialize_data_context(
        {"type": DataContextType.INTERNAL.value, "source": "post", "context": "post"}
    )

    assert context == DataContext(
        type=DataContextType.INTERNAL, source="post", context="post", query=None
    )


def test_data_context_with_an_unknown_type_is_rejected() -> None:
    with pytest.raises(InvalidRenderTreeDataError):
        RenderTreeSerializer().deserialize_data_context(
            {"type": "nope", "source": "post", "context": "post", "query": {}}
        )


def test_style_clone_keeps_effects() -> None:
    assert FULL_STYLE.clone() == FULL_STYLE
