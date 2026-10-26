from django.apps import apps
from django.http import HttpResponse
from pathlib import Path

from mcms_render.renderer import Renderer
from mcms_design import DesignContext

from mcms_render import (
    Renderer,
    RenderTreeSerializer
)
from uuid import UUID, uuid4

from mcms_data.registry import DataRegistry

from .models.destination import Destination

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

    return HttpResponse(html)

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

    # components_config = apps.get_app_config(
    #     "mcms_components",
    # )
    # design_config = apps.get_app_config(
    #     "mcms_design"
    # )

    # design_manager = design_config.manager
    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    # application.theme_repository.create(design_context.theme)
    
    # component_registry = components_config.component_registry

    # data_config = apps.get_app_config(
    #     "mcms_data",
    # )
    # data_registry : DataRegistry = data_config.data_registry
    # data_registry.register("destinations", Destination)
    # renderer = Renderer(component_registry, data_config.data_context_executor)

    # serializer = RenderTreeSerializer()
    # tree = application.serializer.from_file(DEMO_TREE_PATH)

    html = application.renderer.render(page.render_tree, design_context, request)

    # page = Page(
    #     identifier="demo",
    #     title="Demo",
    #     slug="demo",
    #     path="/demo",
    #     render_tree=tree,
    #     status=PageStatus.DRAFT,
    #     metadata={},
    # )

    # application.page_repository.create(page) 

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")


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


    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")


def test(request):
    application = apps.get_app_config("mcms").runtime

    page: Page = application.page_repository.get_by_path(path=request.path, status=PageStatus.PUBLISHED)
    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")