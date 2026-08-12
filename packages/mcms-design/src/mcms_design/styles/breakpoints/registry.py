from mcms_core.registry import Registry

class BreakpointRegistry(
    Registry[str],
):
    """
    Registry of named styles within a theme.
    """

    @property
    def item_name(self) -> str:
        return "Breakpoint"

    def register(
        self,
        breakpoint: str,
    ) -> None:
        """
        Register a style.
        """
        super().register(
            breakpoint.identifier,
            breakpoint.query,
        )

    def unregister(self, name):
        return super().unregister(name)