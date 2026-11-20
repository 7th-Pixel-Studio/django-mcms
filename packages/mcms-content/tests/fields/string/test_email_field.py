import pytest

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.string.email import EmailField


def test_metadata():
    field = EmailField(name="email")

    assert field.identifier == "email"
    assert field.python_type is str

    assert field.metadata.type_name == "Email"
    assert field.metadata.widget == "email"

    assert field.metadata.searchable is True
    assert field.metadata.sortable is False
    assert field.metadata.filterable is True


def test_valid_email():
    field = EmailField(name="email")

    field.validate("john@example.com")


def test_invalid_email():
    field = EmailField(name="email")

    with pytest.raises(FieldValidationError):
        field.validate("not-an-email")


def test_to_python():
    field = EmailField(name="email")

    assert field.to_python(" test@example.com ") == "test@example.com"


def test_blank_allowed():
    field = EmailField(
        name="email",
        allow_blank=True,
    )

    field.validate("")


def test_blank_not_allowed():
    field = EmailField(
        name="email",
        allow_blank=False,
    )

    with pytest.raises(FieldValidationError):
        field.validate("")
