"""
Unit tests for the MCMS HTML renderer.
"""

from unittest.mock import Mock
from uuid import UUID

import pytest

from mcms.components.component import Component
from mcms.components.html import HTMLTagMap
from mcms.components.metadata import ComponentMetadata
from mcms.components.registry import ComponentRegistry
from mcms.content import Choice
from mcms.content.fields import (
    BooleanField,
    ChoiceField,
    TextField,
)
from mcms.data import (
    DataContext,
    DataContextResult,
    DataContextType,
    RuntimeDataContext,
)
from mcms.render.exceptions import InvalidComponentReferenceError
from mcms.render.node import RenderNode
from mcms.render.renderer import Renderer, RenderMode
from mcms.render.tree import RenderTree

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
        {component.metadata.identifier: component for component in components}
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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
        '<p id="00000000-0000-0000-0000-000000000001" class="text">Hello World</p>'
    )


def test_render_uses_component_html_tag():
    component = make_text_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
        "<button "
        'id="00000000-0000-0000-0000-000000000001" '
        'type="submit" '
        'class="button">'
        "Submit"
        "</button>"
    )


def test_render_escapes_content():
    component = make_text_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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

    assert "&lt;script&gt;alert(&#x27;x&#x27;)&lt;/script&gt;" in result


def test_render_omits_content_when_content_field_value_is_none():
    component = make_text_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
        '<h2 id="00000000-0000-0000-0000-000000000001" class="heading">Hello</h2>'
    )


def test_render_supports_all_heading_levels():
    component = make_heading_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
        "<a "
        'id="00000000-0000-0000-0000-000000000001" '
        'href="/about" '
        'class="link">'
        "About"
        "</a>"
    )


def test_render_escapes_attribute_values():
    component = make_link_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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

    assert 'href="&quot; onclick=&quot;alert(1)' in result


def test_render_ignores_values_not_defined_as_attributes():
    component = make_link_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
    executor = Mock()
    renderer = Renderer(registry, executor)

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
        "<img "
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

    executor = Mock()
    renderer = Renderer(registry, executor)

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

    result = renderer.render(tree)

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

    executor = Mock()
    renderer = Renderer(registry, executor)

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

    result = renderer.render(tree)

    assert result == (
        "<div "
        'id="00000000-0000-0000-0000-000000000001" '
        'class="container">'
        "<p "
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

    executor = Mock()
    renderer = Renderer(registry, executor)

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

    result = renderer.render(tree)

    assert result.index("First") < result.index("Second")


def test_render_nested_children_recursively():
    container = make_container_component()
    text = make_text_component()

    registry = make_registry(
        container,
        text,
    )

    executor = Mock()
    renderer = Renderer(registry, executor)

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

    assert result == (
        "<div "
        'id="00000000-0000-0000-0000-000000000001" '
        'class="container">'
        "<div "
        'id="00000000-0000-0000-0000-000000000002" '
        'class="container">'
        "<p "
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
    executor = Mock()
    renderer = Renderer(registry, executor)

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

    executor = Mock()
    renderer = Renderer(registry, executor)

    node = make_node(
        node_id=ROOT_ID,
        component_id="unknown",
        values={},
    )

    tree = make_tree(node)

    with pytest.raises(InvalidComponentReferenceError):
        renderer.render(tree, mode=RenderMode.STRICT)


# ---------------------------------------------------------------------------
# Tree validation
# ---------------------------------------------------------------------------


def test_render_validates_tree_before_rendering():
    component = make_text_component()

    registry = make_registry(component)
    executor = Mock()
    renderer = Renderer(registry, executor)

    node = make_node(
        node_id=ROOT_ID,
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    tree = make_tree(node)

    tree.validate = lambda *args, **kwargs: (_ for _ in ()).throw(
        ValueError("invalid tree"),
    )

    with pytest.raises(ValueError):
        renderer.render(tree)


def test_render_node_inherits_runtime_data_context(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("text"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    context = RuntimeDataContext(
        values={
            "post": "post",
        },
    )

    node = RenderNode(
        component_id="text",
        values={
            "content": "Hello",
        },
    )

    tree = RenderTree(node)

    renderer.render_node(
        node,
        tree,
        data_context=context,
    )

    executor.execute.assert_not_called()


def test_node_with_single_data_context_renders_once(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("text"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    inherited_context = RuntimeDataContext(
        values={
            "page": "page",
        },
    )

    resolved_context = RuntimeDataContext(
        values={
            "post": "post",
        },
    )

    executor.execute.return_value = DataContextResult.single(
        resolved_context,
    )

    data_context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    node = RenderNode(
        component_id="text",
        values={
            "content": "Hello",
        },
        data_context=data_context,
    )

    tree = RenderTree(node)

    renderer.render_node(
        node,
        tree,
        data_context=inherited_context,
    )

    executor.execute.assert_called_once_with(
        data_context,
        inherited_context,
    )


def test_node_renders_once_per_resolved_context(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("text"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    first_context = RuntimeDataContext(
        values={
            "post": "First",
        },
    )

    second_context = RuntimeDataContext(
        values={
            "post": "Second",
        },
    )

    executor.execute.return_value = DataContextResult.multiple(
        (
            first_context,
            second_context,
        ),
    )

    data_context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    node = RenderNode(
        component_id="text",
        values={
            "content": "Post",
        },
        data_context=data_context,
    )

    tree = RenderTree(node)

    result = renderer.render(
        tree,
        None,
    )

    assert result.count("Post") == 2

    executor.execute.assert_called_once()


def test_children_inherit_resolved_data_context(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("container"))
    component_registry.register_component(create_component("text"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    resolved_context = RuntimeDataContext(
        values={
            "post": "Hello from post",
        },
    )

    executor.execute.return_value = DataContextResult.single(
        resolved_context,
    )

    data_context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    parent = RenderNode(
        component_id="container",
        values={},
        data_context=data_context,
    )

    child = RenderNode(
        component_id="text",
        values={
            "content": "Child",
        },
    )

    tree = RenderTree(parent)
    tree.add_child(
        parent.id,
        child,
    )

    renderer.render_node(
        parent,
        tree,
        data_context=RuntimeDataContext(),
    )

    # The child should not execute a DataContext of its own.
    assert executor.execute.call_count == 1


def test_child_receives_parent_runtime_context(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("container"))
    component_registry.register_component(create_component("text"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    resolved_context = RuntimeDataContext(
        values={
            "post": "Post",
        },
    )

    executor.execute.return_value = DataContextResult.single(
        resolved_context,
    )

    data_context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    parent = RenderNode(
        component_id="container",
        values={},
        data_context=data_context,
    )

    child = RenderNode(
        component_id="text",
        values={
            "content": "Child",
        },
    )

    tree = RenderTree(parent)

    tree.add_child(
        parent.id,
        child,
    )

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    rendered_contexts = []

    def capture_render_node(
        node: RenderNode,
        tree: RenderTree,
        design_context=None,
        data_context=None,
        event_collector=None,
    ):
        rendered_contexts.append(
            (node, data_context),
        )

        for node in tree.get_children(node.id):
            renderer.render_node(
                node, tree, design_context, data_context, event_collector
            )

        return ""

    renderer._render_node = capture_render_node

    renderer.render_node(
        parent,
        tree,
        None,
        data_context=RuntimeDataContext(),
    )

    assert rendered_contexts == [
        (parent, resolved_context),
        (child, resolved_context),
    ]


def create_component(
    identifier: str,
) -> Component:
    """
    Create a minimal component with the supplied identifier.
    """
    return Component(
        metadata=ComponentMetadata(
            identifier=identifier,
            label=identifier.capitalize(),
        ),
        fields={"content": TextField(name="content", required=False)},
        content_field="content",
    )


def test_nested_data_context_preserves_parent_context(
    component_registry=ComponentRegistry(),
):
    component_registry.register_component(create_component("container"))
    executor = Mock()

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    post_context = RuntimeDataContext(
        values={
            "post": "Post",
        },
    )

    author_context = RuntimeDataContext(
        values={
            "post": "Post",
            "author": "Author",
        },
    )

    post_data_context = DataContext(
        type=DataContextType.INTERNAL,
        source="posts",
        context="post",
    )

    author_data_context = DataContext(
        type=DataContextType.CONTEXT,
        source="post.authors",
        context="author",
    )

    executor.execute.side_effect = [
        DataContextResult.single(
            post_context,
        ),
        DataContextResult.single(
            author_context,
        ),
    ]

    parent = RenderNode(
        component_id="container",
        values={},
        data_context=post_data_context,
    )

    child = RenderNode(
        component_id="container",
        values={},
        data_context=author_data_context,
    )

    tree = RenderTree(parent)
    tree.add_child(
        parent.id,
        child,
    )

    renderer = Renderer(
        component_registry=component_registry,
        data_context_executor=executor,
    )

    renderer.render_node(
        parent,
        tree,
    )

    assert executor.execute.call_count == 2

    first_call = executor.execute.call_args_list[0]
    second_call = executor.execute.call_args_list[1]

    assert first_call.args[0] == post_data_context

    assert second_call.args[0] == author_data_context
