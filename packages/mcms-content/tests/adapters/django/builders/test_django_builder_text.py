from __future__ import annotations

from django.db import models

from mcms_content.adapters.django.builders.text import (
    TextModelBuilder,
)
from mcms_content.fields.string.text import TextField


def test_build_charfield() -> None:
    field = TextField(
        name="title",
        label="Title",
        max_length=255,
        required=True,
    )

    django_field = TextModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.CharField,
    )

    assert django_field.max_length == 255

    assert django_field.verbose_name == "Title"

    assert django_field.blank is False
