from mcms.content.adapters.django.base import DjangoAdapterMixin
from mcms.content.adapters.django.builders.base import DjangoModelFieldBuilder
from mcms.content.fields.selection.multiple_choice import MultipleChoiceField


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
            "MultipleChoiceField storage has not yet been decided."
        )
