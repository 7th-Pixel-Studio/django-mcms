"""
Security behaviour of the HTML renderer (review items S3, S4, S7 and R3).

* Data values inserted into content are HTML-escaped (S3).
* Attribute values are always quoted and escaped exactly once (S4).
* A value that cannot be resolved leaves its attribute out instead of writing
  error text into the tag (R3).
* The CSRF token belongs to one render call and never leaks into another (S7).
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from unittest.mock import Mock
from uuid import UUID

from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.string.text import TextField
from mcms.data.contexts.runtime import RuntimeDataContext
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")


class _Registry(ComponentRegistry):
    """A component registry pre-filled with the given components."""

    def __init__(self, *components: Component) -> None:
        super().__init__()
        for component in components:
            self.register(component.metadata.identifier, component)


def _metadata(identifier: str, category: str = "content") -> ComponentMetadata:
    return ComponentMetadata(
        identifier=identifier,
        label=identifier.title(),
        description=f"{identifier} component.",
        category=category,
    )


def _text() -> Component:
    return Component(
        metadata=_metadata("text"),
        html_tag="p",
        fields={"content": TextField(name="content")},
        content_field="content",
    )


def _link() -> Component:
    return Component(
        metadata=_metadata("link"),
        html_tag="a",
        fields={"href": TextField(name="href"), "label": TextField(name="label")},
        attribute_fields={"href": "href"},
        content_field="label",
    )


def _sized_box() -> Component:
    return Component(
        metadata=_metadata("box", "structure"),
        html_tag="div",
        fields={"width": IntegerField(name="width")},
        attribute_fields={"width": "width"},
    )


def _form() -> Component:
    return Component(metadata=_metadata("form", "form"), html_tag="form")


def _render_with_data(
    component: Component, values: dict[str, object], data: dict[str, object]
) -> str:
    """Render one node with a data context holding ``data``."""
    renderer = Renderer(_Registry(component), Mock())
    node = RenderNode(
        id=ROOT_ID, component_id=component.metadata.identifier, values=values
    )
    tree = RenderTree(root=node)
    return renderer.render_node(tree.root, tree, None, RuntimeDataContext(data))


@dataclass
class _Post:
    """A stand-in for a record with an unsafe title."""

    title: str = "<script>alert('x')</script>"
    url: str = '" onmouseover="alert(1)'


# --- S3: content ---------------------------------------------------------


def test_data_value_in_content_is_escaped() -> None:
    html = _render_with_data(_text(), {"content": "--post.title--"}, {"post": _Post()})

    assert "<script>" not in html
    assert "&lt;script&gt;" in html


def test_literal_text_around_data_is_escaped_once() -> None:
    html = _render_with_data(
        _text(),
        {"content": "Tom & Jerry: --post.title-- and --post.title--"},
        {"post": _Post()},
    )

    assert "Tom &amp; Jerry" in html
    assert "&amp;amp;" not in html
    assert "<script>" not in html


def test_plain_content_without_expressions_is_escaped() -> None:
    html = _render_with_data(_text(), {"content": "<b>bold</b>"}, {})

    assert "<b>" not in html
    assert "&lt;b&gt;bold&lt;/b&gt;" in html


# --- S4 and R3: attributes -----------------------------------------------


def test_data_value_cannot_break_out_of_an_attribute() -> None:
    html = _render_with_data(
        _link(), {"href": "--post.url--", "label": "Read"}, {"post": _Post()}
    )

    assert 'onmouseover="' not in html
    assert "&quot; onmouseover=&quot;alert(1)" in html


def test_non_string_attribute_values_are_quoted() -> None:
    html = _render_with_data(_sized_box(), {"width": 5}, {})

    assert 'width="5"' in html


def test_unresolvable_attribute_is_left_out_not_written_as_text() -> None:
    html = _render_with_data(_link(), {"href": "--missing.url--", "label": "x"}, {})

    assert "Failed" not in html
    assert "href=" not in html


# --- S7: CSRF token isolation -----------------------------------------------


def _render_form(renderer: Renderer, token: str | None) -> str:
    tree = RenderTree(root=RenderNode(id=ROOT_ID, component_id="form"))
    context = {"csrf_token": token} if token else None
    return renderer.render(tree, csrf_context=context)


def test_csrf_token_is_rendered_into_forms() -> None:
    renderer = Renderer(_Registry(_form()), Mock())

    html = _render_form(renderer, "token-a")

    assert 'name="csrfmiddlewaretoken" value="token-a"' in html


def test_csrf_token_does_not_carry_over_to_the_next_render() -> None:
    renderer = Renderer(_Registry(_form()), Mock())

    _render_form(renderer, "token-a")
    html = _render_form(renderer, None)

    assert "token-a" not in html
    assert renderer.csrf_context is None


def test_concurrent_renders_keep_their_own_csrf_tokens() -> None:
    renderer = Renderer(_Registry(_form()), Mock())
    results: dict[str, str] = {}
    start = threading.Barrier(8)

    def render(token: str) -> None:
        start.wait()
        for _ in range(50):
            html = _render_form(renderer, token)
            if token not in html:
                results[token] = html
                return
        results[token] = "ok"

    threads = [threading.Thread(target=render, args=(f"token-{n}",)) for n in range(8)]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    assert set(results.values()) == {"ok"}


def test_get_forms_get_no_csrf_token() -> None:
    """A search box (method GET) must not put the token in the URL (M3c)."""
    tree = RenderTree(
        root=RenderNode(id=ROOT_ID, component_id="form", values={"method": "get"})
    )

    form = Component(
        metadata=_metadata("form", "form"),
        html_tag="form",
        fields={"method": TextField(name="method")},
    )
    renderer = Renderer(_Registry(form), Mock())

    html = renderer.render(
        tree, csrf_context={"csrf_token": "token-a"}, mode=RenderMode.STRICT
    )

    assert html.startswith("<form")
    assert "csrfmiddlewaretoken" not in html
