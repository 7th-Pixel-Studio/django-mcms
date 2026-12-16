from mcms.core.registry import Registry
from mcms.design.styles.breakpoint import Breakpoint


class BreakpointRegistry(
    Registry[Breakpoint],
):
    """
    Registry of named styles within a theme.
    """

    @property
    def item_name(self) -> str:
        return "Breakpoint"

    def register_breakpoint(
        self,
        breakpoint: Breakpoint,
    ) -> None:
        """
        Register a style.
        """
        super().register(
            breakpoint.identifier,
            breakpoint,
        )
