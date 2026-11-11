from typing import Any

from django.apps import AppConfig

from mcms_layouts.registry import LayoutRegistry

class MCMSLayoutsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "mcms_layouts"
    verbose_name = "MCMS Layouts"

    def __init__(self, app_name: str, app_module: Any | None) -> None:
        super().__init__(app_name, app_module)
        

    def ready(self) -> None:
        from mcms_layouts.manager import LayoutManager
        self.layout_manager: LayoutManager = LayoutManager(LayoutRegistry())