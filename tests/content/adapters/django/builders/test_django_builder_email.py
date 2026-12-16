from __future__ import annotations

from django.db import models

from mcms.content.adapters.django.builders.email import (
    EmailModelBuilder,
)
from mcms.content.fields.string.email import EmailField


def test_build_email_field() -> None:
    field = EmailField(
        name="email",
        label="Email",
        max_length=255,
        required=True,
    )

    django_field = EmailModelBuilder().build(field)

    assert isinstance(
        django_field,
        models.EmailField,
    )
