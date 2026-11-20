from mcms_core.registry import Registry

from mcms_design.styles.style import Style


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
