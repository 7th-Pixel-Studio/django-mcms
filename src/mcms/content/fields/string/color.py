"""
Colour field implementation (M13a).
"""

from __future__ import annotations

import re
from typing import Any, ClassVar, Final

from mcms.content.exceptions import FieldValidationError
from mcms.content.fields.base import FieldDefinition
from mcms.content.fields.string.base import BaseStringField

#: ``#RGB``, ``#RGBA``, ``#RRGGBB`` or ``#RRGGBBAA`` (as theme colours).
COLOR_PATTERN: Final[re.Pattern[str]] = re.compile(
    r"^#(?:[0-9a-fA-F]{3}|[0-9a-fA-F]{4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})$"
)


class ColorField(BaseStringField):
    """A colour in hexadecimal notation: ``#2563eb``."""

    metadata: ClassVar[FieldDefinition] = FieldDefinition(
        identifier="color",
        type_name="Colour",
        python_type=str,
        searchable=False,
        sortable=False,
        filterable=True,
        widget="color",
        description="A colour: #RGB, #RGBA, #RRGGBB or #RRGGBBAA.",
    )

    @staticmethod
    def datatype() -> str:
        """The editor's name for the value type."""
        return "color"

    def _validate(self, value: Any) -> None:
        """Check the colour's notation."""
        super()._validate(value)
        if not isinstance(value, str) or (value == "" and self.allow_blank):
            return
        if not COLOR_PATTERN.fullmatch(value):
            raise FieldValidationError(
                f"'{self.name}' must be a colour such as #2563eb."
            )
