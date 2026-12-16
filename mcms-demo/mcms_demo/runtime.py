# mcms/runtime.py

from pathlib import Path

from django.apps import apps

from mcms.core.event_collector import MCMSEventCollector
from mcms.data.registry import DataRegistry
from mcms.design import DesignManager
from mcms.design.repository import ThemeRepository
from mcms.design.theme import Theme
from mcms.layouts.manager import LayoutManager
from mcms.pages.repository import PageRepository
from mcms.plugins.manager import PluginManager
from mcms.render import Renderer, RenderTreeSerializer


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
        layout_manager: LayoutManager,
    ) -> None:
        self.plugin_manager: PluginManager = plugin_manager
        self.component_registry = component_registry
        self.data_registry = data_registry
        self.data_context_executor = data_context_executor

        self.layout_manager = layout_manager
        self.layout_manager.load()

        self.renderer = Renderer(
            component_registry,
            data_context_executor,
        )

        self.serializer = RenderTreeSerializer()
        self.design_manager = design_manager
        self.page_repository = page_repository
        self.theme_repository = ThemeRepository(
            design_manager.importer, design_manager.exporter
        )
        self.page_editor_event_collector = MCMSEventCollector()
        self.theme_editor_event_collector = MCMSEventCollector()

        self.plugin_manager.init_resolver(
            Path(apps.get_app_config("mcms").path) / "static" / "plugins",
            Path(apps.get_app_config("mcms_editor").path) / "static" / "plugins",
        )
        self.plugin_manager.init_default_plugins()

        self.generate_demo_pages()

    def generate_demo_pages(self):
        from mcms_demo.demo.loader import load_demo_data

        load_demo_data(self)

    def configure_page(
        self, page_html: str, page_css: str | None = None, layout: str | None = None
    ):
        """
        Applies root div, layout, main theme style and all plugins including js files
        """

        plugins: str = "\n".join(
            [
                *[
                    f"<script src={file} defer></script>"
                    for file in self.plugin_manager.load_js_file_list(
                        is_editor=False,
                        is_static=True,
                        is_relative=True,
                        relative_to=Path(apps.get_app_config("mcms").path) / "static",
                    )
                ]
            ]
        )

        theme: Theme = self.theme_repository.get_active()

        if not page_css:
            design_context = self.design_manager.create_context(theme)
            page_css = design_context.compile()

        html: str = (
            f"<div class='root'><style>{page_css}</style>{page_html}{plugins}</div>"
        )

        return html

    def generate_page_html(self, request):
        from django.middleware.csrf import get_token

        from mcms.design import DesignContext
        from mcms.pages import Page, PageStatus

        page: Page = self.page_repository.get_by_path(
            path=request.path, status=PageStatus.PUBLISHED
        )
        theme: Theme = self.theme_repository.get_active()

        design_context: DesignContext = self.design_manager.create_context(theme)
        style_css = design_context.compile()

        final_render_tree = None
        if page.layout:
            if page.layout not in self.layout_manager.layout_registry:
                final_render_tree = page.render_tree
            else:
                layout = self.layout_manager.layout_registry.get(page.layout)
                final_render_tree = self.layout_manager.join_layout_to_content(
                    layout, page.render_tree
                )
        else:
            final_render_tree = page.render_tree

        html = self.renderer.render(
            final_render_tree,
            design_context,
            request,
            csrf_context={
                "csrf_token": get_token(request),
            },
        )

        return self.configure_page(page_html=html, page_css=style_css)
