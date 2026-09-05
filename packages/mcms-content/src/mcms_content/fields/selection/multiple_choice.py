"""
Multiple choice field implementation.
"""
from typing import Any, ClassVar, Generic, TypeVar

from mcms_content.exceptions import FieldValidationError
from mcms_content.fields.base import FieldDefinition
from mcms_content.fields.selection.base import Choice
from mcms_content.fields.selection.base import BaseSelectionField


T = TypeVar("T")


class MultipleChoiceField(
    BaseSelectionField[T],
    Generic[T],
):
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

        raise FieldValidationError(
            f"'{self.name}' must be a list of values."
        )

    def _validate(
        self,
        value: list[T],
    ) -> None:
        """
        Validate selected values.
        """
        for item in value:
            super()._validate(item)

    def _validate_type(
        self,
        value: Choice[T],
    ) -> None:
        
        if not self.choices:
            return object

        expected = self.python_type

        if not isinstance(value, list):
            if (not self.required) and value is None:
                return
            
            raise FieldValidationError(
                f"'{self.name}' must be of type "
                f"list<{expected}>."
            )
        else:
            for item in value:
                if not isinstance(item, self.python_type):
                    raise FieldValidationError(
                        f"'{self.name}' must be of type "
                        f"{expected}. Passed type is {type(value)}"
                    )