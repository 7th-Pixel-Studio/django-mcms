"""
URL attributes that would run code are left out (review item S10).

``javascript:``, ``vbscript:`` and ``data:`` URLs can come from an editor or
from data; the renderer refuses them in every URL attribute, however they are
written, and allows ``data:image/…`` only where an image is loaded.
"""

from __future__ import annotations

from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.string.text import TextField
from mcms.core.event_codes import EventCode
from mcms.core.event_collector import MCMSEventCollector
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer
from mcms.render.safety import is_unsafe_url
from mcms.render.tree import RenderTree

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")


def _component(attribute: str) -> Component:
    return Component(
        metadata=ComponentMetadata(identifier="thing", label="Thing"),
        html_tag="a",
        fields={attribute: TextField(name=attribute)},
        attribute_fields={attribute: attribute},
    )


def _render(
    attribute: str,
    value: str,
    data: dict[str, object] | None = None,
    collector: MCMSEventCollector | None = None,
) -> str:
    component = _component(attribute)
    registry = ComponentRegistry()
    registry.register("thing", component)
    renderer = Renderer(registry, Mock())
    node = RenderNode(id=ROOT_ID, component_id="thing", values={attribute: value})
    tree = RenderTree(root=node)
    return renderer.render_node(
        tree.root, tree, None, RuntimeDataContext(data or {}), collector
    )


@pytest.mark.parametrize(
    "value",
    [
        "javascript:alert(1)",
        "JavaScript:alert(1)",
        " javascript:alert(1)",
        "java\tscript:alert(1)",
        "java\nscript:alert(1)",
        "vbscript:msgbox(1)",
        "data:text/html,<script>alert(1)</script>",
    ],
)
@pytest.mark.parametrize("attribute", ["href", "src", "action", "formaction"])
def test_code_urls_are_refused(attribute: str, value: str) -> None:
    assert is_unsafe_url(attribute, value)


@pytest.mark.parametrize(
    "value",
    [
        "https://example.com/",
        "/about/",
        "#top",
        "mailto:hello@example.com",
        "tel:+441234567890",
        "pages/javascript:-a-guide/",
        "",
    ],
)
def test_ordinary_urls_are_allowed(value: str) -> None:
    assert not is_unsafe_url("href", value)


def test_inline_images_are_allowed_only_where_images_load() -> None:
    png = "data:image/png;base64,iVBORw0KGgo="

    assert not is_unsafe_url("src", png)
    assert not is_unsafe_url("poster", png)
    assert is_unsafe_url("href", png)
    assert is_unsafe_url("src", "data:image/svg+xml,<svg onload=alert(1)>")


def test_other_attributes_are_not_checked() -> None:
    assert not is_unsafe_url("title", "javascript: the good parts")
    assert not is_unsafe_url("data-key", "javascript:")


def test_the_renderer_leaves_an_unsafe_literal_url_out() -> None:
    collector = MCMSEventCollector()

    html = _render("href", "javascript:alert(1)", collector=collector)

    assert "href" not in html
    assert "javascript" not in html
    assert [event.code for event in collector.events] == [
        EventCode.RENDER_ATTRIBUTE_UNSAFE
    ]


def test_the_renderer_checks_urls_after_data_is_resolved() -> None:
    html = _render(
        "href", "--post.website--", {"post": {"website": "javascript:alert(1)"}}
    )

    assert "javascript" not in html


def test_the_renderer_keeps_safe_urls() -> None:
    html = _render("href", "/blog/--post.slug--/", {"post": {"slug": "hello"}})

    assert 'href="/blog/hello/"' in html
