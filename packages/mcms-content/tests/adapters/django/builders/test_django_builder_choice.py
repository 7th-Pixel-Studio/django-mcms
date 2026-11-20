from django.db import models

from mcms_content.adapters.django.builders.choice import ChoiceModelBuilder
from mcms_content.fields.selection.base import Choice
from mcms_content.fields.selection.choice import ChoiceField


def test_builder_identifier():
    assert ChoiceModelBuilder.identifier == "choice"


def test_builder_field_class():
    assert ChoiceModelBuilder.field_class is ChoiceField


def test_build_returns_charfield():
    builder = ChoiceModelBuilder()

    field = ChoiceField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    model_field = builder.build(field)

    assert isinstance(
        model_field,
        models.CharField,
    )


def test_build_maps_choices():
    builder = ChoiceModelBuilder()

    field = ChoiceField(
        name="status",
        choices=[
            Choice("draft", "Draft"),
            Choice("published", "Published"),
        ],
    )

    model_field = builder.build(field)

    assert model_field.choices == [
        ("draft", "Draft"),
        ("published", "Published"),
    ]

    assert model_field.max_length == len("published")
