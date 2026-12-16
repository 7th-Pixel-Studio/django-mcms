from __future__ import annotations

from django.db import models

from mcms.content.adapters.django.builders.url import (
    URLModelBuilder,
)
from mcms.content.fields.string.url import URLField


def test_build_url_field() -> None:
    field = URLField(
        name="url",
        label="URL",
        max_length=255,
        required=True,
    )

    django_field = URLModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.URLField,
    )

    assert django_field.max_length == 255
    assert django_field.blank is False
