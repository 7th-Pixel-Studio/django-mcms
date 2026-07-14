from django.db import models

from mcms_content.adapters.django.builders.float import (
    FloatModelBuilder,
)
from mcms_content.fields.numeric.float import FloatField


def test_build_float_field() -> None:
    field = FloatField(
        name="float",
        label="Float",
        required=True,
        unique=True
    )

    django_field = FloatModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.FloatField,
    )

    assert django_field.blank is False
    assert django_field.unique is True