"""
Registry for Django model field builders.
"""


from typing import Type

from mcms_content.adapters.django.builders.base import DjangoModelFieldBuilder

from mcms_core.registry import Registry


class ModelBuilderRegistry(
    Registry[Type[DjangoModelFieldBuilder]]
):
    """
    Registry for Django model field builders.

    Builders are keyed by the field identifier they support.
    """

    def register(
        self,
        builder: Type[DjangoModelFieldBuilder],
    ) -> None:
        """
        Register a Django model field builder.

        Parameters
        ----------
        builder:
            Builder class to register.
        """

        super().register(
            name=builder.identifier,
            item=builder,
        )

    def create(
        self,
        identifier: str,
    ) -> DjangoModelFieldBuilder:
        """
        Create a builder instance.

        Parameters
        ----------
        identifier:
            Field identifier.

        Returns
        -------
        DjangoModelFieldBuilder
            Instantiated builder.
        """

        builder = self.get(identifier)

        return builder()