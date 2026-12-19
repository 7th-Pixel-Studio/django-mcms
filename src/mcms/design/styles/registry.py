"""Registries used by :mod:`mcms.design.styles`."""

from mcms.core.registry import Registry
from mcms.design.styles.style import Style


class StyleRegistry(
    Registry[Style],
):
    """
    Registry of named styles within a theme.
    """

    @property
    def item_name(self) -> str:
        """Name of the items, used in error messages."""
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
