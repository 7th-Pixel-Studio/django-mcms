import uuid

from django.db import models
from django.test.utils import isolate_apps

from mcms_core.models import UUIDModel

class UUIDTestModel(UUIDModel):
    """Concrete UUID model."""

    name = models.CharField(max_length=100)

    class Meta:
        app_label = "tests"

def test_uuid_is_primary_key(db) -> None:
    field = UUIDTestModel._meta.get_field("id")

    assert field.primary_key is True
    assert field.editable is False
    assert field.default == uuid.uuid4