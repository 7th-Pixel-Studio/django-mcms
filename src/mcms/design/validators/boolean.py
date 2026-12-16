from mcms.design.exceptions import DesignValidationError
from mcms.design.validators.base import BaseValidator


class BooleanValidator(BaseValidator[bool]):
    @classmethod
    def validate(
        cls,
        value: bool,
    ) -> None:

        if not isinstance(value, bool):
            raise DesignValidationError("Invalid boolean value.")
