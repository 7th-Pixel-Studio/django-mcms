from abc import ABC
from abc import abstractmethod
from typing import Generic
from typing import TypeVar


T = TypeVar("T")


class BaseValidator(
    ABC,
    Generic[T],
):
    """
    Base class for all validators.
    """

    @classmethod
    @abstractmethod
    def validate(
        cls,
        value: T,
    ) -> None:
        """
        Validate a value.

        Raises:
            DesignValidationError
        """
