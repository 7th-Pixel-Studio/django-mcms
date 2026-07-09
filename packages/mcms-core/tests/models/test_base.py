from django.db import models
from django.test.utils import isolate_apps

from mcms_core.models import BaseModel

class DummyModel(BaseModel):
    """Concrete model for testing."""
    name = models.CharField(max_length=100)

    class Meta:
        app_label = "tests"

def test_base_model_is_abstract() -> None:
    """The base model should be abstract."""

    assert BaseModel._meta.abstract is True

def test_dummy_model_is_concrete() -> None:
    """A subclass should become concrete."""

    assert DummyModel._meta.abstract is False