from mcms_design.validators.base import BaseValidator
from mcms_design.exceptions import DesignValidationError

class BooleanValidator(BaseValidator[bool]):

    @classmethod
    def validate(
        cls,
        value: bool,
    ) -> None:

        if not isinstance(value, bool):
            raise DesignValidationError(
                "Invalid boolean value."
            )