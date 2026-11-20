from datetime import time

from django.db import models

from mcms_content.adapters.django.builders.time import (
    TimeModelBuilder,
)
from mcms_content.fields.temporal.time import TimeField


def test_builder_identifier():
    assert TimeModelBuilder.identifier == "time"


def test_builder_field_class():
    assert TimeModelBuilder.field_class is TimeField


def test_build_returns_time_field():
    builder = TimeModelBuilder()

    field = TimeField(
        name="opening_time",
    )

    model_field = builder.build(field)

    assert isinstance(
        model_field,
        models.TimeField,
    )


def test_build_maps_configuration():
    builder = TimeModelBuilder()

    default = time(9, 0)

    field = TimeField(
        name="opening_time",
        required=True,
        unique=True,
        default=default,
        help_text="Office opening time",
    )

    model_field = builder.build(field)

    assert model_field.unique is True
    assert model_field.default == default
    assert model_field.help_text == "Office opening time"

    assert model_field.null is False
    assert model_field.blank is False


def test_build_optional_field():
    builder = TimeModelBuilder()

    field = TimeField(
        name="opening_time",
        required=False,
    )

    model_field = builder.build(field)

    assert model_field.null is True
    assert model_field.blank is True
