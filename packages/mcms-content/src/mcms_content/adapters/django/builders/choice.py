from django.db import models

from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.selection.choice import ChoiceField
from mcms_content.adapters.django.base import DjangoAdapterMixin
from mcms_content.exceptions import UnsupportedFieldError

from uuid import UUID

class ChoiceModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Django builder for ChoiceField.
    """

    identifier = "choice"

    field_class = ChoiceField

    def build(
        self,
        field: ChoiceField,
    ) -> models.Field:

        field_class = self._model_field_class(field)

        kwargs = self._common_kwargs(field)

        if field_class is models.CharField:
            kwargs.update(
                self._char_kwargs(field)
            )

        return field_class(**kwargs)

    def _common_kwargs(
        self,
        field: ChoiceField,
    ) -> dict:
        return {
            "choices": [
                (
                    choice.value,
                    choice.label,
                )
                for choice in field.choices
            ],
            "null": not field.required,
            "blank": not field.required,
            "unique": field.unique,
            "default": field.default,
            "help_text": field.help_text,
        }

    def _char_kwargs(
        self,
        field: ChoiceField,
    ) -> dict:

        return {
            "max_length": max(
                len(str(choice.value))
                for choice in field.choices
            )
        }


    def _model_field_class(
        self,
        field: ChoiceField,
    ) -> type[models.Field]:
        """
        Determine the appropriate Django model field.
        """

        TYPE_MAPPING = {
            str: models.CharField,
            int: models.IntegerField,
            float: models.FloatField,
            bool: models.BooleanField,
            UUID: models.UUIDField,
        }

        value_type = field.python_type

        try: 
            return TYPE_MAPPING[value_type]
        except:
            raise UnsupportedFieldError(
                f"Unsupported choice type: {value_type!r}"
            )
        