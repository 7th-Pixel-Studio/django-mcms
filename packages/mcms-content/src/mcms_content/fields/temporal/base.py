from datetime import date, datetime, time
from typing import TypeVar, Generic

from mcms_content.exceptions import FieldValidationError

from mcms_content.fields.base import Field


T = TypeVar("T")


class BaseTemporalField(Field, Generic[T]):
    """
    Base class for temporal field types.
    """

    def __init__(
        self,
        *,
        name: str,
        label: str | None = None,
        required: bool = False,
        unique: bool = False,
        default: T | None = None,
        help_text: str = "",
        minimum: T | None = None,
        maximum: T | None = None,
    ) -> None:
        super().__init__(
            name=name,
            label=label,
            required=required,
            unique=unique,
            default=default,
            help_text=help_text,
        )

        self.minimum = minimum
        self.maximum = maximum

    def _validate(
        self,
        value: T,
    ) -> None:
        """
        Validate temporal range.
        """

        if (
            self.minimum is not None
            and value < self.minimum
        ):
            raise FieldValidationError(
                f"'{self.name}' must not be before {self.minimum}."
            )

        if (
            self.maximum is not None
            and value > self.maximum
        ):
            raise FieldValidationError(
                f"'{self.name}' must not be after {self.maximum}."
            )