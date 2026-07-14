from django.db import models

from mcms_content.adapters.django.builders.decimal import (
    DecimalModelBuilder,
)
from mcms_content.fields.numeric.decimal import DecimalField


def test_build_decimal_field() -> None:
    field = DecimalField(
        name="decimal",
        label="Decimal",
        required=True,
        unique=True
    )

    django_field = DecimalModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.DecimalField,
    )

    assert django_field.blank is False
    assert django_field.unique is True