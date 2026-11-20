from mcms_content.adapters.django.builders.registry import ModelBuilderRegistry
from mcms_content.adapters.django.builders.text import TextModelBuilder
from mcms_content.adapters.django.adapter import DjangoModelFieldAdapter
from mcms_content.fields.string.text import TextField

from django.db import models


def test_django_adapter_field_conversion():
    registry = ModelBuilderRegistry()

    registry.register(TextModelBuilder)

    adapter = DjangoModelFieldAdapter(registry)

    field = TextField(name="text")

    django_field = adapter.adapt(field)

    assert isinstance(
        django_field,
        models.CharField,
    )
