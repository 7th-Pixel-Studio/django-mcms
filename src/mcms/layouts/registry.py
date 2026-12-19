"""Registry of the layouts read so far (the database is the source of truth)."""

from __future__ import annotations

from mcms.core.registry import Registry
from mcms.layouts.layout import MCMSLayout


class LayoutRegistry(Registry[MCMSLayout]):
    """Layouts by identifier."""

    def register_layout(self, layout: MCMSLayout) -> None:
        """Register ``layout`` under its identifier."""
        super().register(layout.identifier, layout)
