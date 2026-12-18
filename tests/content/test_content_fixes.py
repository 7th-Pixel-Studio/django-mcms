"""
Content fields (M7a): the fixes made while typing the package.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields import __all__ as field_names
from mcms.content.fields.numeric.decimal import DecimalField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.selection.multiple_choice import MultipleChoiceField
from mcms.content.fields.string.text import TextField
from mcms.content.fields.string.url import URLField
from mcms.content.fields.temporal.date import DateField
from mcms.content.registry import FieldRegistry, register_builtin_fields

CHOICES = [Choice("a", "A"), Choice("b", "B"), Choice("c", "C")]


def test_a_single_choice_field_ignores_item_limits_of_the_choices() -> None:
    """Before, maximum_items compared against the number of choices."""
    field = ChoiceField(name="pick", choices=CHOICES[:2], maximum_items=3)

    field.validate("a")


def test_multiple_choice_limits_count_the_selected_values() -> None:
    field = MultipleChoiceField(
        name="tags", choices=CHOICES, minimum_items=1, maximum_items=2
    )

    field.validate(["a"])
    field.validate(["a", "b"])
    with pytest.raises(FieldValidationError, match="at most 2"):
        field.validate(["a", "b", "c"])
    with pytest.raises(FieldValidationError, match="at least 1"):
        field.validate([])


@pytest.mark.parametrize(
    "options",
    [
        {"choices": []},
        {"choices": CHOICES, "minimum_items": 0},
        {"choices": CHOICES, "minimum_items": 3, "maximum_items": 2},
    ],
)
def test_bad_choice_configurations_are_refused(options: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        ChoiceField(name="pick", **options)  # type: ignore[arg-type]


def test_multiple_choice_items_must_have_the_choices_type() -> None:
    field = MultipleChoiceField(name="tags", choices=CHOICES)

    with pytest.raises(FieldValidationError, match="must be a list"):
        field.validate("a")
    with pytest.raises(FieldValidationError, match="holds a"):
        field.validate([1])


def test_decimal_accepts_empty_values_and_expressions() -> None:
    field = DecimalField(name="price", max_digits=5, decimal_places=2)

    field.validate(None)
    field.validate("--product.price--")
    field.validate(Decimal("123.45"))
    with pytest.raises(FieldValidationError, match="finite"):
        field.validate(Decimal("NaN"))


def test_numbers_explain_bad_values() -> None:
    with pytest.raises(FieldValidationError, match="not a valid int"):
        IntegerField(name="count").to_python("three")


def test_optional_urls_may_be_empty() -> None:
    field = URLField(name="link")

    field.validate(None)
    field.validate("https://example.com/")
    with pytest.raises(FieldValidationError, match="valid url"):
        field.validate("not a url")


def test_text_to_js_handles_none_and_escapes() -> None:
    field = TextField(name="title")

    assert field.to_js(None) is None
    assert field.to_js(' <b>"x"</b> ') == "&lt;b&gt;&quot;x&quot;&lt;/b&gt;"


def test_dates_skip_bound_values() -> None:
    field = DateField(name="when", minimum=date(2026, 1, 1))

    field.validate("--event.date--")
    with pytest.raises(FieldValidationError, match="before"):
        field.validate(date(2025, 12, 31))


def test_every_builtin_field_type_is_registered() -> None:
    """Before, only TextField was."""
    registry = FieldRegistry()

    register_builtin_fields(registry)

    assert len(registry) == len(set(field_names))
    assert {"text", "url", "choice", "multiple_choice", "decimal", "date"} <= set(
        registry.keys()
    )
    assert isinstance(registry.create("integer", name="count"), IntegerField)
