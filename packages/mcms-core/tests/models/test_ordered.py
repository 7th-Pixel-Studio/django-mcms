from django.db import models
from django.test.utils import isolate_apps

from mcms_core.models import OrderedModel

class OrderedTestModel(OrderedModel):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "tests"

def test_ordered_model_fields(db) -> None:
    field = OrderedTestModel._meta.get_field("order")

    assert field.default == 0
    assert field.editable is True
    assert field.db_index is True