from datetime import datetime

from django.db import models

from mcms.content.adapters.django.builders.datetime import DateTimeModelBuilder
from mcms.content.fields.temporal.datetime import DateTimeField


def test_build_returns_datetime_field():
    builder = DateTimeModelBuilder()

    field = DateTimeField(
        name="published_at",
    )

    model_field = builder.build(field)

    assert isinstance(
        model_field,
        models.DateTimeField,
    )


def test_build_maps_configuration():
    builder = DateTimeModelBuilder()

    default = datetime(
        2026,
        7,
        14,
        12,
        30,
    )

    field = DateTimeField(
        name="published_at",
        required=True,
        unique=True,
        default=default,
        help_text="Publication datetime",
    )

    model_field = builder.build(field)

    assert model_field.unique is True
    assert model_field.default == default
    assert model_field.help_text == "Publication datetime"

    assert model_field.null is False
    assert model_field.blank is False


def test_build_optional_field():
    builder = DateTimeModelBuilder()

    field = DateTimeField(
        name="published_at",
        required=False,
    )

    model_field = builder.build(field)

    assert model_field.null is True
    assert model_field.blank is True


def test_builder_identifier():
    assert DateTimeModelBuilder.identifier == "datetime"


def test_builder_field_class():
    assert DateTimeModelBuilder.field_class is DateTimeField
