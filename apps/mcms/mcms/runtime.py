# mcms/runtime.py

from pathlib import Path
from django.templatetags.static import static
from django.apps import apps
from django.conf import settings

from mcms_data.registry import DataRegistry
from mcms_render import Renderer, RenderTreeSerializer
from mcms_design import DesignManager
from mcms_pages.repository import PageRepository
from mcms_design.repository import ThemeRepository
from mcms_core.event_collector import MCMSEventCollector
from mcms_plugins.registry import PluginRegistry
from mcms_plugins.resolver import PluginAssetResolver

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
        plugin_registry: PluginRegistry
    ) -> None:
        self.plugin_registry = plugin_registry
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
        self.plugin_resolver = PluginAssetResolver(Path(apps.get_app_config("mcms").path) / "static", Path(apps.get_app_config("mcms_plugins").path) / "static",  )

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

        self.plugin_resolver.initiate_plugins()

        plugins: str = "\n".join(
            [
                f"<script src={static("mcms/plugin/js/mcms_popup_runtime.js")} defer></script>",
                f"<script src={static("mcms/plugin/js/mcms_navigation_runtime.js")} defer></script>",
                f"<script src={static("mcms/plugin/js/mcms_form_runtime.js")} defer></script>",
                *[f"<script src={self.plugin_resolver.resolve_file(plugin, "js", file)} defer></script>" for key, plugin in self.plugin_registry.items() for file in self.plugin_resolver.resolve_plugin(plugin, "js")]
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
