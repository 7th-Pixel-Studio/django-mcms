"""
Base implementation for selection fields.
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field


@dataclass(
    frozen=True,
    slots=True,
)
class Choice[T]:
    """
    Represents a selectable value.
    """

    value: T

    label: str

    description: str = ""

    disabled: bool = False

    def serialize(self) -> dict[Any, str]:
        """Return ``{value: label}``."""
        return {
            self.value: self.label,
        }


class BaseSelectionField[T](Field):
    """
    Base class for selection fields.

    ``minimum_items`` and ``maximum_items`` limit how many values a
    multiple-choice field may hold (see ``MultipleChoiceField``).

    Raises
    ------
    ValueError
        When created with no choices, duplicate values, or limits that
        contradict each other.
    """

    def __init__(
        self,
        *,
        name: str,
        choices: Iterable[Choice[T]],
        label: str | None = None,
        required: bool = False,
        unique: bool = False,
        default: T | None = None,
        help_text: str = "",
        minimum_items: int | None = None,
        maximum_items: int | None = None,
    ) -> None:
        """Initialise the field with its choices (at least one, distinct values)."""
        super().__init__(
            name=name,
            label=label,
            required=required,
            unique=unique,
            default=default,
            help_text=help_text,
        )

        self.choices = tuple(choices)
        self.minimum_items = minimum_items
        self.maximum_items = maximum_items

        self._validate_choices()
        self._python_type: type = type(self.choices[0].value)

    def defn_serialize(self) -> dict[str, Any]:
        """
        Describe the field for the editor.

        ``choices`` maps each value to its label; JSON object keys are always
        text, so ``values`` also lists the values with their own types (e.g.
        the numbers of a heading's ``level``), for the editor to send back.
        """
        return {
            **super().defn_serialize(),
            "choices": {
                key: value
                for choice in self.choices
                for key, value in choice.serialize().items()
            },
            "values": [choice.value for choice in self.choices],
        }

    @property
    def python_type(self) -> type:
        """The type of the choices' values (that of the first choice)."""
        return self._python_type

    def _validate_choices(self) -> None:
        """Check the configuration: some choices, distinct values, sane limits."""
        if not self.choices:
            raise ValueError(f"'{self.name}' needs at least one choice.")

        values = [choice.value for choice in self.choices]

        if len(values) != len(set(values)):
            raise ValueError(f"'{self.name}' contains duplicate choice values.")

        for limit in ("minimum_items", "maximum_items"):
            value = getattr(self, limit)
            if value is not None and value <= 0:
                raise ValueError(f"'{self.name}': '{limit}' must be at least 1.")
        if (
            self.minimum_items is not None
            and self.maximum_items is not None
            and self.minimum_items > self.maximum_items
        ):
            raise ValueError(
                f"'{self.name}': 'minimum_items' cannot be greater than 'maximum_items'."
            )

    @property
    def values(self) -> tuple[T, ...]:
        """
        Return all selectable values.
        """

        return tuple(choice.value for choice in self.choices)

    @property
    def labels(self) -> tuple[str, ...]:
        """
        Return all labels.
        """

        return tuple(choice.label for choice in self.choices)

    def get_choice(
        self,
        value: T,
    ) -> Choice[T]:
        """
        Return the matching choice.
        """

        for choice in self.choices:
            if choice.value == value:
                return choice

        raise KeyError(value)

    def get_label(
        self,
        value: T,
    ) -> str:
        """
        Return the label for a value.
        """

        return self.get_choice(value).label

    def _validate(self, value: Any) -> None:
        """Check that the value is one of the choices."""
        if value is None:
            if self.required:
                raise FieldValidationError(f"'{self.name}' is required.")
            return

        if value not in self.values:
            raise FieldValidationError(
                f"'{value}' is not a valid choice for '{self.name}'."
            )
