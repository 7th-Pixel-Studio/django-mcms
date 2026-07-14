from django.db import models

from mcms_content.adapters.django.builders.slug import (
    SlugModelBuilder,
)
from mcms_content.fields.string.slug import SlugField


def test_build_slug_field() -> None:
    field = SlugField(
        name="slug",
        label="Slug",
        max_length=255,
        required=True,
        unique=True
    )

    django_field = SlugModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.SlugField,
    )

    assert django_field.max_length == 255
    assert django_field.blank is False
    assert django_field.unique is True