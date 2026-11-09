# mcms/runtime.py

from pathlib import Path
from django.apps import apps

from mcms_data.registry import DataRegistry
from mcms_render import Renderer, RenderTreeSerializer
from mcms_design import DesignManager
from mcms_pages.repository import PageRepository
from mcms_design.repository import ThemeRepository
from mcms_core.event_collector import MCMSEventCollector
from mcms_plugins.manager import PluginManager

from mcms_design.theme import Theme

class MCMSRuntime:
    def __init__(
        self,
        *,
        component_registry,
        data_registry: DataRegistry,
        data_context_executor,
        design_manager: DesignManager,
        page_repository: PageRepository,
        plugin_manager: PluginManager,
    ) -> None:
        self.plugin_manager: PluginManager = plugin_manager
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

        self.plugin_manager.init_resolver(
            Path(apps.get_app_config("mcms").path) / "static" / "plugins", 
            Path(apps.get_app_config("mcms_editor").path) / "static" / "plugins"
        )
        self.plugin_manager.init_default_plugins()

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

        try:
            self.theme_repository.get(identifier="default")
        except:
            self.theme_repository.create(self.design_context.theme)

        try:
            self.theme_repository.get_active()
        except:
            default_theme = self.theme_repository.get_default()
            self.theme_repository.set_active(theme_id=default_theme.id)

        try:
            from mcms_pages import Page, PageStatus
            page = Page(
                identifier="demo",
                title="Demo",
                slug="demo",
                path="/demo",
                render_tree=self.test_page,
                status=PageStatus.DRAFT,
                metadata={},
            )
            self.page_repository.create(page=page)
        except:
            pass

    def configure_page(self, page_html: str, page_css: str | None = None):
        """
            Applies root div, layout, main theme style and all plugins including js files
        """

        plugins: str = "\n".join(
            [
                *[f"<script src={file} defer></script>" for file in self.plugin_manager.load_js_file_list(
                    is_editor=False, 
                    is_static=True,
                    is_relative=True,
                    relative_to=Path(apps.get_app_config("mcms").path) / "static"
                )]
            ]
        )

        theme: Theme = self.theme_repository.get_active()

        if not page_css:
            design_context = self.design_manager.create_context(theme)
            page_css = design_context.compile()

        html: str = (
            "<div class='root'>"
            f"<style>{page_css}</style>"
            f"{page_html}"
            f"{plugins}"
            "</div>"
        )
        
        return html
