"""Registries used by :mod:`mcms.design.styles.breakpoints`."""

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
        """Name of the items, used in error messages."""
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
