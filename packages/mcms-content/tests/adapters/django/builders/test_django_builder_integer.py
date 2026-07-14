from django.db import models

from mcms_content.adapters.django.builders.integer import (
    IntegerModelBuilder,
)
from mcms_content.fields.numeric.integer import IntegerField


def test_build_integer_field() -> None:
    field = IntegerField(
        name="integer",
        label="Integer",
        required=True,
        unique=True
    )

    django_field = IntegerModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.IntegerField,
    )

    assert django_field.blank is False
    assert django_field.unique is True