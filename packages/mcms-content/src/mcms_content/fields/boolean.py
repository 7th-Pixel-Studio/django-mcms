"""
Boolean field implementation.
"""

from typing import Any, ClassVar

from mcms_content.fields.base import Field, FieldDefinition

from mcms_content.exceptions import FieldValidationError


class BooleanField(Field):
    """
    Field representing a boolean value.
    """

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="boolean",
        type_name="Boolean",
        python_type=bool,
        searchable=True,
        sortable=True,
        filterable=True,
        widget="checkbox",
        description="Boolean value.",
    )

    @staticmethod
    def datatype() -> str:
        return "boolean"

    def to_python(
        self,
        value: Any,
    ) -> bool | None:
        """
        Convert a value to a boolean.
        """
        if value is None:
            return None

        if isinstance(value, bool):
            return value

        if isinstance(value, int):
            return bool(value)

        if isinstance(value, str):
            value = value.strip().lower()

            if value in {
                "true",
                "1",
                "yes",
                "on",
            }:
                return True

            if value in {
                "false",
                "0",
                "no",
                "off",
            }:
                return False

        raise FieldValidationError(
            f"'{self.name}' could not be converted to a boolean."
        )

    def to_js(self, value):
        return self.to_python(value)
