"""
Multiple choice field implementation.
"""

from __future__ import annotations

from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.selection.base import BaseSelectionField


class MultipleChoiceField[T](BaseSelectionField[T]):
    """
    Field representing multiple selectable values.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="multiple_choice",
        type_name="Multiple Choice",
        python_type=list,
        multiple=True,
        searchable=True,
        sortable=False,
        filterable=True,
        widget="checkbox-group",
        description="Multiple selectable values.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "multiple_choice"

    def to_python(
        self,
        value: Any,
    ) -> list[T]:
        """
        Convert a value to a list.
        """
        if value is None:
            return []

        if isinstance(value, list):
            return value

        if isinstance(value, tuple):
            return list(value)

        if isinstance(value, set):
            return list(value)

        raise FieldValidationError(f"'{self.name}' must be a list of values.")

    def _validate(self, value: Any) -> None:
        """Check each selected value, and how many there are."""
        if value is None:
            return
        for item in value:
            super()._validate(item)
        count = len(value)
        if self.minimum_items is not None and count < self.minimum_items:
            raise FieldValidationError(
                f"'{self.name}' needs at least {self.minimum_items} value(s)."
            )
        if self.maximum_items is not None and count > self.maximum_items:
            raise FieldValidationError(
                f"'{self.name}' allows at most {self.maximum_items} value(s)."
            )

    def _validate_type(self, value: Any) -> None:
        """Check that the value is a list of values of the choices' type."""
        expected = self.python_type

        if not isinstance(value, list):
            if (not self.required) and value is None:
                return
            raise FieldValidationError(f"'{self.name}' must be a list of {expected}.")

        for item in value:
            if not isinstance(item, expected):
                raise FieldValidationError(
                    f"'{self.name}' must be a list of {expected}; "
                    f"it holds a {type(item)}."
                )
