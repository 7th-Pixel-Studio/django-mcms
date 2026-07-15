from mcms_core.registry import Registry

from mcms_design.styles.property import StyleProperty
from mcms_design.styles.style import Style


class StylePropertyRegistry(Registry[type[StyleProperty]]):
    """
    Registry of style properties.

    The registry stores all supported style properties and
    provides lookup by identifier.
    """

    def register(
        self,
        property: StyleProperty,
    ) -> None:
        """
        Register a style property.
        """
        super().register(property.identifier, property)

    def unregister(self, name):
        return super().unregister(name)


class StyleRegistry(
    Registry[Style],
):
    """
    Registry of named styles within a theme.
    """

    @property
    def item_name(self) -> str:
        return "Style"

    def register(
        self,
        name: str,
        style: Style,
    ) -> None:
        """
        Register a style.
        """
        super().register(
            name,
            style,
        )

    def unregister(self, name):
        return super().unregister(name)