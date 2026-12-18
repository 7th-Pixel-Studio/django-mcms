"""
Base field definitions for django-mcms.

This module provides the abstract base implementation for every MCMS
field type. Field classes describe the semantics and behaviour of a
piece of content independently of any framework-specific implementation.

Field instances are the canonical source of truth for content
definitions. Adapters are responsible for translating them into Django
model fields, form fields, JSON Schema and other representations.
"""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass
from typing import Any, ClassVar

from mcms.content.exceptions import FieldValidationError


@dataclass(
    frozen=True,
    slots=True,
)
class FieldDefinition:
    """
    Immutable metadata describing a field type.

    The metadata describes the capabilities of a field rather than its
    implementation. It is framework-agnostic: the editor reads it through
    ``defn_serialize()``.
    """

    #: Stable identifier used by the registry.
    identifier: str

    #: Human-readable field name.
    type_name: str

    #: Python type represented by the field.
    python_type: type | tuple[type, ...]

    #: Indicates whether multiple values are supported.
    multiple: bool = False

    #: Indicates whether the field may be searched.
    searchable: bool = False

    #: Indicates whether the field may be sorted.
    sortable: bool = False

    #: Indicates whether the field may be filtered.
    filterable: bool = False

    # Indicates whether the field is repeatable (allows multiple value instances)
    repeatable: bool = False

    #: Suggested editor widget.
    widget: str | None = None

    #: Description of the field.
    description: str = ""

    def serialize(self) -> dict[str, Any]:
        """Describe the field type (for tools and documentation)."""
        return {
            "identifier": self.identifier,
            "type_name": self.type_name,
            "multiple": self.multiple,
            "searchable": self.searchable,
            "sortable": self.sortable,
            "filterable": self.filterable,
            "repeatable": self.repeatable,
            "widget": self.widget,
            "description": self.description,
        }


class Field(ABC):
    """
    Base class for every MCMS field.

    Field instances describe a single configured field within a content
    type.

    Subclasses are responsible for implementing type-specific
    validation and value conversion.
    """

    #: Metadata describing the field type (set by each field class).
    metadata: ClassVar[FieldDefinition]

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        default: Any = None,
        unique: bool = False,
        help_text: str = "",
    ) -> None:
        """
        Initialise a field definition.

        Parameters
        ----------
        name:
            Unique field name.

        label:
            Human-readable label.

        required:
            Whether a value is mandatory.

        default:
            Default value.

        unique:
            Whether a value is unique.

        help_text:
            Help text shown by user interfaces.
        """
        self.name = name
        self.label = label or name.replace("_", " ").title()
        self.required = required
        self.default = default
        self.unique = unique
        self.help_text = help_text

    def defn_serialize(self) -> dict[str, Any]:
        """Describe the configured field for the editor (at least its type)."""
        return {
            "type": self.identifier,
        }

    @property
    def identifier(self) -> str:
        """
        Return the field type identifier.
        """
        return self.metadata.identifier

    @property
    def python_type(self) -> type | tuple[type, ...]:
        """
        Return the Python type (or types) represented by this field.
        """
        return self.metadata.python_type

    def validate(self, value: Any) -> None:
        """
        Validate a value.

        The base implementation calls _validate() and _validate_required()
        which are protected functions overridden by the subclasses.

        Parameters
        ----------
        value:
            Value to validate.

        Raises
        ------
        FieldValidationError
            If a required value is missing.
        """
        self._validate_required(value)
        self._validate_type(value)
        self._validate(value)

    def _validate(self, value: Any) -> None:  # noqa: B027  (a hook, not abstract)
        """Check a value the type check accepted; subclasses add their rules."""

    def _validate_required(self, value: Any) -> None:
        """
        Validates whether required values are present

         Parameters
        ----------
        value:
            Value to validate.

        Raises
        ------
        FieldValidationError
            If a required value is missing.
        """
        if self.required and value is None:
            raise FieldValidationError(f"'{self.name}' is required.")

    def _validate_type(
        self,
        value: Any,
    ) -> None:
        """
        Check the value's Python type.

        ``None`` passes for optional fields, and a data expression
        (``--post.title--``) for any field: it is checked when the page renders.
        """
        expected = self.python_type

        if not isinstance(value, expected):
            if (not self.required) and value is None:
                return
            if type(value) is str and value.startswith("--") and value.endswith("--"):
                return
            raise FieldValidationError(
                f"'{self.name}' must be of type "
                f"{expected}. Current Type is {type(value)}"
            )

    def to_python(self, value: Any) -> Any:
        """
        Convert a value into its Python representation.

        The default implementation returns the value unchanged.
        """
        return value

    def to_js(self, value: Any) -> Any:
        """
        Convert a value into its Javascript representation.

        The default implementation returns the value unchanged.
        """
        return self.to_python(value)

    def serialize(self, value: Any) -> Any:
        """
        Serialize a Python value.

        The default implementation performs no conversion.
        """
        return value

    def deserialize(self, value: Any) -> Any:
        """
        Deserialize an external value.

        The default implementation delegates to ``to_python()``.
        """
        return self.to_python(value)
