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

RETRO_TREE_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "site-retro.json"
)

RETRO_THEME_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "theme-retro.json"
)

def retro(request):
    serializer = RenderTreeSerializer()

    components_config = apps.get_app_config(
        "mcms_components",
    )
    design_config = apps.get_app_config(
        "mcms_design"
    )

    design_manager = design_config.manager
    design_context: DesignContext = design_manager.load_theme(RETRO_THEME_PATH)
    style_css = design_context.compile()

    
    component_registry = components_config.component_registry

    renderer = Renderer(component_registry)

    tree = serializer.from_file(RETRO_TREE_PATH)

    html = renderer.render(tree, design_context)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")


FUTURE_TREE_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "site-future.json"
)

FUTURE_THEME_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "theme-future.json"
)

def future(request):
    serializer = RenderTreeSerializer()

    components_config = apps.get_app_config(
        "mcms_components",
    )
    design_config = apps.get_app_config(
        "mcms_design"
    )

    design_manager = design_config.manager
    design_context: DesignContext = design_manager.load_theme(FUTURE_THEME_PATH)
    style_css = design_context.compile()

    
    component_registry = components_config.component_registry

    renderer = Renderer(component_registry)

    tree = serializer.from_file(FUTURE_TREE_PATH)

    html = renderer.render(tree, design_context)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")

GLASS_TREE_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "site-glass.json"
)

GLASS_THEME_PATH = (
    Path(__file__).resolve().parent
    / "demo"
    / "theme-glass.json"
)

def glass(request):
    serializer = RenderTreeSerializer()

    components_config = apps.get_app_config(
        "mcms_components",
    )
    design_config = apps.get_app_config(
        "mcms_design"
    )

    design_manager = design_config.manager
    design_context: DesignContext = design_manager.load_theme(GLASS_THEME_PATH)
    style_css = design_context.compile()

    
    component_registry = components_config.component_registry

    renderer = Renderer(component_registry)

    tree = serializer.from_file(GLASS_TREE_PATH)

    html = renderer.render(tree, design_context)

    return HttpResponse(f"<div class='root'><style>{style_css}</style>" + html + "</div>")