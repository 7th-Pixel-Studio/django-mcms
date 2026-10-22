# mcms/runtime.py

from pathlib import Path

from mcms_data.registry import DataRegistry
from mcms_render import Renderer, RenderTreeSerializer
from mcms_design import DesignManager
from mcms_pages.repository import PageRepository
from mcms_design.repository import ThemeRepository
from mcms_core.event_collector import MCMSEventCollector


class MCMSRuntime:
    def __init__(
        self,
        *,
        component_registry,
        data_registry: DataRegistry,
        data_context_executor,
        design_manager: DesignManager,
        page_repository: PageRepository,
    ) -> None:
        self.component_registry = component_registry
        self.data_registry = data_registry
        self.data_context_executor = data_context_executor

        self.renderer = Renderer(
            component_registry,
            data_context_executor,
        )

        self.serializer = RenderTreeSerializer()
        self.design_manager = design_manager
        self.page_repository = page_repository
        self.theme_repository = ThemeRepository(design_manager.importer, design_manager.exporter)
        self.page_editor_event_collector = MCMSEventCollector()
        self.theme_editor_event_collector = MCMSEventCollector()

        DEMO_THEME_PATH = (
            Path(__file__).resolve().parent
            / "demo"
            / "theme.json"
        )

        self.design_context = self.design_manager.load_theme(DEMO_THEME_PATH)

        TEST_PAGE_PATH = (
            Path(__file__).resolve().parent
            / "demo"
            / "site.json"
        )

        self.test_page = self.serializer.from_file(TEST_PAGE_PATH)