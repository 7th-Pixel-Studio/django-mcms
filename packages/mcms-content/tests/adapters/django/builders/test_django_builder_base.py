import pytest
from django.db import models

from mcms_content.adapters.django.builders.base import (
    DjangoModelFieldBuilder,
)


def test_builder_is_abstract() -> None:
    """
    DjangoModelFieldBuilder cannot be instantiated directly.
    """

    with pytest.raises(TypeError):
        DjangoModelFieldBuilder()


class DummyBuilder(DjangoModelFieldBuilder):
    identifier = "dummy"

    def build(self, field):
        return models.TextField()


def test_builder_identifier() -> None:
    """
    Builder exposes its identifier.
    """

    assert DummyBuilder.identifier == "dummy"


def test_builder_returns_model_field() -> None:
    """
    Builder returns a Django model field.
    """

    builder = DummyBuilder()

    field = builder.build(None)

    assert isinstance(field, models.Field)
