from django.apps import apps
from django.http import HttpResponse
from pathlib import Path

from mcms_render.renderer import Renderer
from mcms_design import DesignContext

from mcms_render import (
    Renderer,
    RenderTreeSerializer
)

from .sandbox import create_basic_page


def home(request):
    components_config = apps.get_app_config(
        "mcms_components",
    )

    component_registry = components_config.component_registry

    tree = create_basic_page(
        component_registry,
    )

    renderer = Renderer(
        component_registry,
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
    serializer = RenderTreeSerializer()

    components_config = apps.get_app_config(
        "mcms_components",
    )
    design_config = apps.get_app_config(
        "mcms_design"
    )

    design_manager = design_config.manager
    design_context: DesignContext = design_manager.load_theme(DEMO_THEME_PATH)
    style_css = design_context.compile()

    
    component_registry = components_config.component_registry

    renderer = Renderer(component_registry)

    tree = serializer.from_file(DEMO_TREE_PATH)

    html = renderer.render(tree, design_context)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")