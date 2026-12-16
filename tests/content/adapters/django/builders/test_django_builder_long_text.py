from django.db import models

from mcms.content.adapters.django.builders.long_text import (
    LongTextModelBuilder,
)
from mcms.content.fields.string.long_text import LongTextField


def test_build_returns_text_field():
    builder = LongTextModelBuilder()

    field = LongTextField(name="content")

    django_field = builder.build(field)

    assert isinstance(django_field, models.TextField)
