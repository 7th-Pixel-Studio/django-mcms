"""
Base adapter definitions for django-mcms.
"""

from abc import ABC, abstractmethod
from typing import Generic, TypeVar

from mcms.content.fields.base import Field

T = TypeVar("T")


class FieldAdapter(ABC, Generic[T]):
    """
    Base class for all field adapters.

    Field adapters translate MCMS field definitions into another
    representation, such as Django model fields, form fields,
    JSON Schema or GraphQL types.
    """

    @abstractmethod
    def adapt(
        self,
        field: Field,
    ) -> T:
        """
        Convert an MCMS field into another representation.
        """
        raise NotImplementedError
