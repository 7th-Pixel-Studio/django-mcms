"""
Tests for the MCMS Component domain object.
"""

import pytest

from mcms_components import Component, ComponentMetadata
from mcms_content.fields.string.text import TextField


def create_text_component() -> Component:
    """
    Create a simple Text component for testing.
    """
    return Component(
        metadata=ComponentMetadata(
            identifier="text",
            label="Text",
        ),
        fields={
            "content": TextField(
                name="content",
                required=True,
            ),
        },
        defaults={
            "content": "Hello world",
        },
    )


def test_component_name():
    """
    A component should expose its metadata name directly.
    """
    component = create_text_component()

    assert component.name == "text"


def test_component_label():
    """
    A component should expose its metadata label directly.
    """
    component = create_text_component()

    assert component.label == "Text"


def test_component_is_leaf_when_it_has_no_children():
    """
    A component without children should be identified as a leaf.
    """
    component = create_text_component()

    assert component.is_leaf is True
    assert component.is_composite is False


def test_component_is_composite_when_it_has_children():
    """
    A component containing child components should be identified as
    composite.
    """
    text = create_text_component()

    container = Component(
        metadata=ComponentMetadata(
            identifier="container",
            label="Container",
        ),
        children=(text,),
    )

    assert container.is_leaf is False
    assert container.is_composite is True


def test_component_children_are_components():
    """
    Components should directly contain other Component objects.

    No separate composition node is required.
    """
    text = create_text_component()

    container = Component(
        metadata=ComponentMetadata(
            identifier="container",
            label="Container",
        ),
        children=(text,),
    )

    assert container.children == (text,)
    assert isinstance(container.children[0], Component)


def test_component_can_create_a_nested_tree():
    """
    Components should support arbitrary recursive nesting.
    """
    text = create_text_component()

    column = Component(
        metadata=ComponentMetadata(
            identifier="column",
            label="Column",
        ),
        children=(text,),
    )

    row = Component(
        metadata=ComponentMetadata(
            identifier="row",
            label="Row",
        ),
        children=(column,),
    )

    container = Component(
        metadata=ComponentMetadata(
            identifier="container",
            label="Container",
        ),
        children=(row,),
    )

    assert container.children[0] is row
    assert row.children[0] is column
    assert column.children[0] is text


def test_component_can_access_field():
    """
    Components should expose their configured mcms_content fields.
    """
    component = create_text_component()

    content_field = component.field("content")

    assert isinstance(content_field, TextField)
    assert content_field.name == "content"


def test_component_has_field():
    """
    Components should be able to determine whether a field exists.
    """
    component = create_text_component()

    assert component.has_field("content") is True
    assert component.has_field("missing") is False


def test_component_fields_are_immutable():
    """
    The component's field mapping should not be directly mutable.
    """
    component = create_text_component()

    with pytest.raises(TypeError):
        component.fields["other"] = TextField(
            identifier="other",
        )


def test_component_defaults_are_immutable():
    """
    The component's default values should not be directly mutable.
    """
    component = create_text_component()

    with pytest.raises(TypeError):
        component.defaults["content"] = "Changed"


def test_component_children_are_stored_as_tuple():
    """
    Component children should be normalized to an immutable tuple.
    """
    text = create_text_component()

    component = Component(
        metadata=ComponentMetadata(
            identifier="container",
            label="Container",
        ),
        children=[text],
    )

    assert isinstance(component.children, tuple)


def test_component_is_immutable():
    """
    A component should not allow its top-level attributes to be replaced.
    """
    component = create_text_component()

    with pytest.raises(AttributeError):
        component.metadata = ComponentMetadata(
            identifier="image",
            label="Image",
        )