from datetime import date

from django.db import models

from mcms_content.adapters.django.builders.date import DateModelBuilder
from mcms_content.fields.temporal.date import DateField


def test_build_returns_date_field():
    builder = DateModelBuilder()

    field = DateField(
        name="published",
    )

    model_field = builder.build(field)

    assert isinstance(
        model_field,
        models.DateField,
    )


def test_build_maps_configuration():
    builder = DateModelBuilder()

    default = date(2026, 1, 1)

    field = DateField(
        name="published",
        required=True,
        unique=True,
        default=default,
        help_text="Publication date",
    )

    model_field = builder.build(field)

    assert model_field.unique is True
    assert model_field.default == default
    assert model_field.help_text == "Publication date"

    assert model_field.null is False
    assert model_field.blank is False


def test_build_optional_field():
    builder = DateModelBuilder()

    field = DateField(
        name="published",
        required=False,
    )

    model_field = builder.build(field)

    assert model_field.null is True
    assert model_field.blank is True


def test_builder_identifier():
    assert DateModelBuilder.identifier == "date"


def test_builder_field_class():
    assert DateModelBuilder.field_class is DateField
