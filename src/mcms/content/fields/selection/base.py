"""
Base implementation for selection fields.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any, Generic, TypeVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import Field

T = TypeVar("T")


@dataclass(
    frozen=True,
    slots=True,
)
class Choice(Generic[T]):
    """
    Represents a selectable value.
    """

    value: T

    label: str

    description: str = ""

    disabled: bool = False

    def serialize(self) -> dict[str, Any]:
        return {
            self.value: self.label,
        }


class BaseSelectionField(
    Field,
    Generic[T],
):
    """
    Base class for selection fields.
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
        super().__init__(
            name=name,
            label=label,
            required=required,
            unique=unique,
            default=default,
            help_text=help_text,
        )

        self.choices = tuple(choices)

        self._validate_choices()
        self._python_type = type(self.choices[0].value)
        self.minimum_items = minimum_items
        self.maximum_items = maximum_items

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
    def python_type(self):
        return self._python_type

    def _validate_choices(self) -> None:
        """
        Validate the configured choices.
        """

        values = [choice.value for choice in self.choices]

        if len(values) != len(set(values)):
            raise ValueError(f"'{self.name}' contains duplicate choice values.")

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

    def _validate(
        self,
        value: T,
    ) -> None:
        """
        Validate the selected value.
        """

        if (
            self.minimum_items is not None
            and self.maximum_items is not None
            and self.minimum_items > self.maximum_items
        ):
            raise FieldValidationError(
                "'minimum_items' cannot be greater than 'maximum_items'."
            )

        if self.minimum_items is not None:
            if self.minimum_items <= 0:
                raise FieldValidationError("'minimum_items' cannot be <= 0")

            if len(self.choices) < self.minimum_items:
                raise FieldValidationError(
                    f"Items should not be less than minimum_items value '{self.minimum_items}'"
                )

        if self.maximum_items is not None:
            if self.maximum_items <= 0:
                raise FieldValidationError("'maximum_items' cannot be <= 0")

            if len(self.choices) < self.maximum_items:
                raise FieldValidationError(
                    f"Items should not exceed maximum_items value '{self.maximum_items}"
                )

        if value is None:
            if self.required:
                raise FieldValidationError(f"'{self.name}' is required.")
            return

        if value not in self.values:
            raise FieldValidationError(
                f"'{value}' is not a valid choice for '{self.name}'."
            )
