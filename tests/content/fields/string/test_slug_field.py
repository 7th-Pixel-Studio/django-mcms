import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.string.slug import SlugField


def test_metadata():
    field = SlugField(name="slug")

    assert field.identifier == "slug"
    assert field.python_type is str

    assert field.metadata.type_name == "Slug"
    assert field.metadata.widget == "slug"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is True
    assert field.metadata.filterable is True


def test_valid_slug():
    field = SlugField(name="slug")

    field.validate("my_slug")


def test_invalid_slug():
    field = SlugField(name="slug")

    with pytest.raises(FieldValidationError):
        field.validate("not a slug")


def test_to_python():
    field = SlugField(name="slug")

    assert field.to_python("slug") == "slug"


def test_blank_allowed():
    field = SlugField(
        name="slug",
        allow_blank=True,
    )

    field.validate("")


def test_blank_not_allowed():
    field = SlugField(
        name="slug",
        allow_blank=False,
    )

    with pytest.raises(FieldValidationError):
        field.validate("")
