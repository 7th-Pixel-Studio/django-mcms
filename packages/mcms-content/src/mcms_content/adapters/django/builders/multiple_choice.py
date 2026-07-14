from django.db import models

from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms_content.fields.selection.multiple_choice import MultipleChoiceField
from mcms_content.adapters.django.base import DjangoAdapterMixin



class MultipleChoiceModelBuilder(
    DjangoAdapterMixin,
    DjangoModelFieldBuilder,
):
    """
    Django builder for MultipleChoiceField.
    """

    identifier = "multiple_choice"

    field_class = MultipleChoiceField

    def build(
        self,
        field: MultipleChoiceField,
    ):
        raise NotImplementedError(
            "MultipleChoiceField storage has not yet "
            "been decided."
        )