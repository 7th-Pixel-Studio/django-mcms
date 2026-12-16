from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.fields.base import Field


def test_adapter_mixin_common_kwargs():
    class DummyMixin(DjangoAdapterMixin):
        pass

    field = Field(name="text", help_text="Help Text", default="text")

    kwargs = DummyMixin().common_kwargs(field)
    assert "verbose_name" in kwargs
    assert "blank" in kwargs
    assert "default" in kwargs
    assert "help_text" in kwargs
