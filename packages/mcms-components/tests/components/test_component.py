"""
Tests for the MCMS Component domain object.
"""

from mcms_content.exceptions import FieldValidationError
import pytest

from mcms_components import Component, ComponentMetadata
from mcms_content.fields.string.text import TextField
from mcms_components.component import Component
from mcms_components.metadata import ComponentMetadata
from mcms_content.fields import IntegerField, TextField
from mcms_components.exceptions import ComponentValidationError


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

def test_validate_values_validates_attribute_field_reference():
    """
    validate_values() should resolve an attribute field to the
    corresponding component field and validate the supplied value
    using that field.
    """
    component = Component(
        metadata=ComponentMetadata(
            identifier="test",
            label="Test",
            description="Test component.",
            category="test",
        ),
        html_tag="div",
        fields={
            "id": TextField(
                name="id",
                required=False,
            ),
        },
        attribute_fields={
            "id": "id",
        },
    )

    component.validate_values(
        {
            "id": "test-id",
        },
    )


def test_validate_values_raises_for_invalid_attribute_field_value():
    """
    validate_values() should raise ComponentValidationError when a value
    supplied through an attribute field fails validation.
    """
    component = Component(
        metadata=ComponentMetadata(
            identifier="test",
            label="Test",
            description="Test component.",
            category="test",
        ),
        html_tag="div",
        fields={
            "id": IntegerField(
                name= "ID",
                required=False,
            ),
        },
        attribute_fields={
            "id": "id",
        },
    )

    with pytest.raises(FieldValidationError):
        component.validate_values(
            {
                "id": "not-an-integer",
            },
        )


def test_validate_values_raises_when_required_attribute_field_is_missing():
    """
    validate_values() should raise ComponentValidationError when an
    attribute field references a required field and the value is missing.
    """
    component = Component(
        metadata=ComponentMetadata(
            identifier="test",
            label="Test",
            description="Test component.",
            category="test",
        ),
        html_tag="div",
        fields={
            "id": TextField(
                name="id",
                required=True,
            ),
        },
        attribute_fields={
            "id": "id",
        },
    )

    with pytest.raises(ComponentValidationError):
        component.validate_values({})