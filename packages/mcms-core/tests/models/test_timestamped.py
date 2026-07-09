from django.db import models
from django.test.utils import isolate_apps

from mcms_core.models import TimestampedModel

class TimestampModel(TimestampedModel):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "tests"

def test_timestamp_model_fields(db) -> None:
    created_at_field = TimestampModel._meta.get_field("created_at")
    updated_at_field = TimestampModel._meta.get_field("updated_at")
    
    assert created_at_field.auto_now_add is True
    assert updated_at_field.auto_now is True