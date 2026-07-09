from django.db import models
from django.test.utils import isolate_apps

from mcms_core.models import PublishedModel

class PublishedTestModel(PublishedModel):
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "tests"

def test_published_model_fields(db) -> None:
    published_at_field = PublishedTestModel._meta.get_field("published_at")
    unpublished_at_field = PublishedTestModel._meta.get_field("unpublished_at")
    is_published_field = PublishedTestModel._meta.get_field("is_published")


    assert published_at_field.null is True
    assert unpublished_at_field.null is True
    assert is_published_field.default is False