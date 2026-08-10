from django.apps import apps
from django.http import HttpResponse

from mcms_render.renderer import Renderer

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