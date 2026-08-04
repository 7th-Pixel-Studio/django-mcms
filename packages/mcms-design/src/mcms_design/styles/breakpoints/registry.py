from mcms_core.registry import Registry

from mcms_design.styles.breakpoint import Breakpoint

class BreakpointRegistry(
    Registry[Breakpoint],
):
    """
    Registry of named styles within a theme.
    """

    @property
    def item_name(self) -> str:
        return "Breakpoint"

    def register(
        self,
        breakpoint: Breakpoint,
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