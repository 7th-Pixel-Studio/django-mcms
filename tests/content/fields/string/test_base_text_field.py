import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.string.text import TextField

# ============================================================================
# Initialisation
# ============================================================================


def test_defaults():
    field = TextField(name="title")

    assert field.name == "title"
    assert field.label == "Title"

    assert field.required is False
    assert field.default is None

    assert field.max_length is None
    assert field.min_length == 0

    assert field.strip is True
    assert field.allow_blank is True


def test_custom_values():
    field = TextField(
        name="title",
        label="Page Title",
        required=True,
        default="Home",
        help_text="Displayed in menus.",
        max_length=255,
        min_length=5,
        strip=False,
        allow_blank=False,
    )

    assert field.label == "Page Title"

    assert field.required is True
    assert field.default == "Home"

    assert field.help_text == "Displayed in menus."

    assert field.max_length == 255
    assert field.min_length == 5

    assert field.strip is False
    assert field.allow_blank is False


# ============================================================================
# to_python
# ============================================================================


def test_to_python_returns_none():
    field = TextField(name="title")

    assert field.to_python(None) is None


def test_to_python_converts_to_string():
    field = TextField(name="title")

    assert field.to_python(123) == "123"


def test_to_python_strips_whitespace():
    field = TextField(name="title")

    assert field.to_python("  Hello  ") == "Hello"


def test_to_python_preserves_whitespace():
    field = TextField(
        name="title",
        strip=False,
    )

    assert field.to_python("  Hello  ") == "  Hello  "


# ============================================================================
# Validation
# ============================================================================


def test_validate_accepts_valid_text():
    field = TextField(
        name="title",
        min_length=3,
        max_length=10,
    )

    field.validate("Hello")


def test_validate_rejects_blank():
    field = TextField(
        name="title",
        allow_blank=False,
    )

    with pytest.raises(FieldValidationError):
        field.validate("")


def test_validate_accepts_blank():
    field = TextField(
        name="title",
        allow_blank=True,
    )

    field.validate("")


def test_validate_min_length():
    field = TextField(
        name="title",
        min_length=5,
    )

    with pytest.raises(FieldValidationError):
        field.validate("abc")


def test_validate_max_length():
    field = TextField(
        name="title",
        max_length=5,
    )

    with pytest.raises(FieldValidationError):
        field.validate("abcdef")


def test_validate_none_when_not_required():
    field = TextField(name="title")

    field.validate(None)


def test_validate_required():
    field = TextField(
        name="title",
        required=True,
    )

    with pytest.raises(FieldValidationError):
        field.validate(None)
