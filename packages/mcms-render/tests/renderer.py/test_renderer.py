"""
Unit tests for the MCMS HTML renderer.
"""

from uuid import UUID

import pytest
import re

from mcms_components.component import Component
from mcms_components.html import HTMLTagMap
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import (
    BooleanField,
    ChoiceField,
    TextField,
)
from mcms_content import Choice

from mcms_render.node import RenderNode
from mcms_render.tree import RenderTree
from mcms_render.renderer import Renderer


# ---------------------------------------------------------------------------
# Test constants
# ---------------------------------------------------------------------------

ROOT_ID = UUID("00000000-0000-0000-0000-000000000001")
CHILD_ID = UUID("00000000-0000-0000-0000-000000000002")
SECOND_CHILD_ID = UUID("00000000-0000-0000-0000-000000000003")
GRANDCHILD_ID = UUID("00000000-0000-0000-0000-000000000004")


# ---------------------------------------------------------------------------
# Component registry
# ---------------------------------------------------------------------------


class DummyComponentRegistry:
    def __init__(self, components):
        self.components = components

    def get(self, identifier):
        return self.components[identifier]


# ---------------------------------------------------------------------------
# Component definitions
# ---------------------------------------------------------------------------


def make_text_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="text",
            label="Text",
            description="Text component.",
            category="content",
        ),
        html_tag="p",
        fields={
            "content": TextField(name="content"),
        },
        content_field="content",
    )


def make_heading_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="heading",
            label="Heading",
            description="Heading component.",
            category="content",
        ),
        html_tag=HTMLTagMap(
            field="level",
            values={
                1: "h1",
                2: "h2",
                3: "h3",
                4: "h4",
                5: "h5",
                6: "h6",
            },
        ),
        fields={
            "level": ChoiceField(
                name="level",
                choices=[
                    Choice(value=1, label="Heading 1"),
                    Choice(value=2, label="Heading 2"),
                    Choice(value=3, label="Heading 3"),
                    Choice(value=4, label="Heading 4"),
                    Choice(value=5, label="Heading 5"),
                    Choice(value=6, label="Heading 6"),
                ],
            ),
            "content": TextField(name="content"),
        },
        content_field="content",
    )


def make_button_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="button",
            label="Button",
            description="Button component.",
            category="form",
        ),
        html_tag="button",
        fields={
            "content": TextField(name="content"),
            "type": TextField(name="type"),
            "disabled": BooleanField(
                name="disabled",
                required=False,
            ),
        },
        attribute_fields={
            "type": "type",
            "disabled": "disabled",
        },
        content_field="content",
    )


def make_link_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="link",
            label="Link",
            description="Link component.",
            category="content",
        ),
        html_tag="a",
        fields={
            "href": TextField(name="href"),
            "label": TextField(name="label"),
        },
        attribute_fields={
            "href": "href",
        },
        content_field="label",
    )


def make_image_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="image",
            label="Image",
            description="Image component.",
            category="content",
        ),
        html_tag="img",
        fields={
            "src": TextField(name="src"),
            "alt": TextField(name="alt"),
        },
        attribute_fields={
            "src": "src",
            "alt": "alt",
        },
    )


def make_container_component():
    return Component(
        metadata=ComponentMetadata(
            identifier="container",
            label="Container",
            description="Container component.",
            category="structure",
        ),
        html_tag="div",
    )


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def make_registry(*components):
    return DummyComponentRegistry(
        {
            component.metadata.identifier: component
            for component in components
        }
    )


def make_node(
    *,
    node_id,
    component_id,
    values=None,
):
    values = dict(values or {})

    return RenderNode(
        id=node_id,
        component_id=component_id,
        values=values,
    )


def make_tree(
    root,
):
    return RenderTree(root=root)


# ---------------------------------------------------------------------------
# Basic rendering
# ---------------------------------------------------------------------------


def test_render_renders_simple_component():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "Hello World",
        },
    )

    tree = make_tree(node)

    result = renderer.render(tree)

    assert result == (
        '<p id="00000000-0000-0000-0000-000000000001" '
        'class="text">'
        "Hello World"
        "</p>"
    )


def test_render_uses_component_html_tag():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result.startswith("<p ")
    assert result.endswith("</p>")


# ---------------------------------------------------------------------------
# Content field
# ---------------------------------------------------------------------------


def test_render_uses_content_field_as_element_content():
    component = make_button_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="button",
        values={
            "content": "Submit",
            "type": "submit",
            "disabled": False,
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result == (
        '<button '
        'id="00000000-0000-0000-0000-000000000001" '
        'type="submit" '
        'class="button">'
        "Submit"
        "</button>"
    )


def test_render_escapes_content():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "<script>alert('x')</script>",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert (
        "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;"
        in result
    )


def test_render_omits_content_when_content_field_value_is_none():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": None,
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result.endswith("</p>")


# ---------------------------------------------------------------------------
# Dynamic HTML tags
# ---------------------------------------------------------------------------


def test_render_resolves_dynamic_html_tag():
    component = make_heading_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="heading",
        values={
            "level": 2,
            "content": "Hello",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result == (
        '<h2 id="00000000-0000-0000-0000-000000000001" '
        'class="heading">'
        "Hello"
        "</h2>"
    )


def test_render_supports_all_heading_levels():
    component = make_heading_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    for level in range(1, 7):
        node = make_node(
            node_id=ROOT_ID,
            component_id="heading",
            values={
                "level": level,
                "content": "Heading",
            },
        )

        result = renderer.render(
            make_tree(node),
        )

        assert result.startswith(
            f"<h{level} ",
        )

        assert result.endswith(
            f"</h{level}>",
        )


# ---------------------------------------------------------------------------
# Attributes
# ---------------------------------------------------------------------------


def test_render_renders_component_attributes():
    component = make_link_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="link",
        values={
            "href": "/about",
            "label": "About",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result == (
        '<a '
        'id="00000000-0000-0000-0000-000000000001" '
        'href="/about" '
        'class="link">'
        "About"
        "</a>"
    )


def test_render_escapes_attribute_values():
    component = make_link_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="link",
        values={
            "href": '" onclick="alert(1)',
            "label": "Click",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert (
        'href="&quot; onclick=&quot;alert(1)'
        in result
    )


def test_render_ignores_values_not_defined_as_attributes():
    component = make_link_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="link",
        values={
            "href": "/about",
            "label": "About",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert 'label="About"' not in result


# ---------------------------------------------------------------------------
# Boolean attributes
# ---------------------------------------------------------------------------


def test_render_true_boolean_attribute():
    component = make_button_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="button",
        values={
            "content": "Submit",
            "type": "submit",
            "disabled": True,
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert "disabled" in result
    assert 'disabled="True"' not in result


def test_render_false_boolean_attribute():
    component = make_button_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="button",
        values={
            "content": "Submit",
            "type": "submit",
            "disabled": False,
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert "disabled" not in result


def test_render_none_attribute():
    component = make_link_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="link",
        values={
            "href": None,
            "label": "About",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert "href=" not in result


# ---------------------------------------------------------------------------
# Void elements
# ---------------------------------------------------------------------------


def test_render_void_element_without_closing_tag():
    component = make_image_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="image",
        values={
            "src": "/image.jpg",
            "alt": "An image",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert result == (
        '<img '
        'id="00000000-0000-0000-0000-000000000001" '
        'src="/image.jpg" '
        'alt="An image" '
        'class="image">'
    )

    assert "</img>" not in result


def test_render_void_element_does_not_render_children():
    image = make_image_component()
    text = make_text_component()

    registry = make_registry(
        image,
        text,
    )

    renderer = Renderer(registry)

    child = make_node(
        node_id=CHILD_ID,
        component_id="text",
        values={
            "content": "Invalid child",
        },
    )

    node = make_node(
        node_id=ROOT_ID,
        component_id="image",
        values={
            "src": "/image.jpg",
            "alt": "An image",
        },
    )

    tree = make_tree(node)
    tree.add_child(node.id, child)

    result = renderer.render(
        tree
    )

    assert "Invalid child" not in result
    assert "</img>" not in result


# ---------------------------------------------------------------------------
# Recursive rendering
# ---------------------------------------------------------------------------


def test_render_renders_children():
    container = make_container_component()
    text = make_text_component()

    registry = make_registry(
        container,
        text,
    )

    renderer = Renderer(registry)

    child = make_node(
        node_id=CHILD_ID,
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    root = make_node(
        node_id=ROOT_ID,
        component_id="container",
    )

    tree = make_tree(root)
    tree.add_child(root.id, child)

    result = renderer.render(
        tree
    )

    assert result == (
        '<div '
        'id="00000000-0000-0000-0000-000000000001" '
        'class="container">'
        '<p '
        'id="00000000-0000-0000-0000-000000000002" '
        'class="text">'
        "Hello"
        "</p>"
        "</div>"
    )


def test_render_preserves_child_order():
    container = make_container_component()
    text = make_text_component()

    registry = make_registry(
        container,
        text,
    )

    renderer = Renderer(registry)

    first = make_node(
        node_id=CHILD_ID,
        component_id="text",
        values={
            "content": "First",
        },
    )

    second = make_node(
        node_id=SECOND_CHILD_ID,
        component_id="text",
        values={
            "content": "Second",
        },
    )

    root = make_node(
        node_id=ROOT_ID,
        component_id="container",
    )

    tree = make_tree(root)
    tree.add_child(root.id, first)
    tree.add_child(root.id, second)

    result = renderer.render(
        tree
    )

    assert result.index("First") < result.index("Second")


def test_render_nested_children_recursively():
    container = make_container_component()
    text = make_text_component()

    registry = make_registry(
        container,
        text,
    )

    renderer = Renderer(registry)

    grandchild = make_node(
        node_id=GRANDCHILD_ID,
        component_id="text",
        values={
            "content": "Deep content",
        },
    )

    child = make_node(
        node_id=CHILD_ID,
        component_id="container",
    )

    root = make_node(
        node_id=ROOT_ID,
        component_id="container",
    )

    tree = make_tree(root)
    tree.add_child(root.id, child)
    tree.add_child(child.id, grandchild)
    result = renderer.render(tree)

    print(result)

    assert result == (
        '<div '
        'id="00000000-0000-0000-0000-000000000001" '
        'class="container">'
        '<div '
        'id="00000000-0000-0000-0000-000000000002" '
        'class="container">'
        '<p '
        'id="00000000-0000-0000-0000-000000000004" '
        'class="text">'
        "Deep content"
        "</p>"
        "</div>"
        "</div>"
    )


# ---------------------------------------------------------------------------
# Registry resolution
# ---------------------------------------------------------------------------


def test_render_resolves_component_using_component_id():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    result = renderer.render(
        make_tree(node),
    )

    assert "<p " in result


def test_render_raises_when_component_is_not_registered():
    registry = make_registry()

    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="unknown",
        values={},
    )

    tree = make_tree(node)

    with pytest.raises(KeyError):
        renderer.render(tree)


# ---------------------------------------------------------------------------
# Tree validation
# ---------------------------------------------------------------------------


def test_render_validates_tree_before_rendering():
    component = make_text_component()

    registry = make_registry(component)
    renderer = Renderer(registry)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    tree = make_tree(node)

    tree.validate = lambda reg: (_ for _ in ()).throw(
        ValueError("invalid tree"),
    )

    with pytest.raises(ValueError):
        renderer.render(tree)