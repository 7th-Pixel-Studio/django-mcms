from mcms_core.registry import Registry
from mcms_layouts.layout import MCMSLayout


class LayoutRegistry(Registry[MCMSLayout]):
    def register_layout(self, layout: MCMSLayout) -> None:
        return super().register(layout.identifier, layout)
