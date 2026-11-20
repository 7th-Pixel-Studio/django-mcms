from __future__ import annotations

from django.db import models

from mcms_content.adapters.django.builders.richtext import (
    RichTextModelBuilder,
)
from mcms_content.fields.string.richtext import RichTextField


def test_build_charfield() -> None:
    field = RichTextField(
        name="richtext",
        label="Rich Text",
        max_length=255,
        required=True,
    )

    django_field = RichTextModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.CharField,
    )

    assert django_field.max_length == 255

    assert django_field.blank is False
