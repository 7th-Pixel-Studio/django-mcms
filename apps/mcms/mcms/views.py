from django.apps import apps
from django.http import HttpResponse
from pathlib import Path

from mcms_render.renderer import Renderer
from mcms_design import DesignContext

from mcms_render import Renderer

from .sandbox import create_basic_page
from mcms_pages import Page, PageStatus
from mcms_design.theme import Theme

def home(request):
    components_config = apps.get_app_config(
        "mcms_components",
    )

    component_registry = components_config.component_registry

    tree = create_basic_page(
        component_registry,
    )

    data_config = apps.get_app_config(
        "mcms_data",
    )
    renderer = Renderer(
        component_registry,
        data_config.data_context_executor
    )

    html = renderer.render(tree)

    application = apps.get_app_config("mcms").runtime

    return application.configure_page(page_html=html, page_css=None)

DEMO_TREE_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "site.json"
)

DEMO_THEME_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "theme.json"
)


def demo(request):
    application = apps.get_app_config("mcms").runtime

    page: Page = application.page_repository.get_by_path(path=request.path, status=PageStatus.PUBLISHED)
    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request)

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))


def demotest(request):
    application = apps.get_app_config("mcms").runtime

    tree = application.serializer.from_file(DEMO_TREE_PATH)
    page = Page(
        identifier="demo",
        title="Demo",
        slug="demo",
        path="/demo",
        render_tree=tree,
        status=PageStatus.PUBLISHED,
        metadata={},
    )

    design_context = application.design_manager.load_theme(DEMO_THEME_PATH)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request)

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))


def test(request):
    application = apps.get_app_config("mcms").runtime

    page: Page = application.page_repository.get_by_path(path=request.path, status=PageStatus.PUBLISHED)
    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request)

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))