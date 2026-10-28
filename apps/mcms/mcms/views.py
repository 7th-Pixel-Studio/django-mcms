from django.apps import apps
from django.http import HttpResponse, JsonResponse, HttpRequest
from django.middleware.csrf import get_token
from pathlib import Path

from django.views.decorators.http import require_POST
from datetime import date

from mcms_render.renderer import Renderer
from mcms_design import DesignContext

from mcms_render import Renderer

from .sandbox import create_basic_page
from mcms_pages import Page, PageStatus
from mcms_design.theme import Theme

@require_POST
def receive_test_data(request: HttpRequest) -> HttpResponse:
    """
    Receive and validate form submissions from the MCMS renderer.

    Expects standard HTML form data, not a JSON request body.
    """

    # Read the submitted values.
    name = request.POST.get("name", "").strip()
    email = request.POST.get("email", "").strip()
    submitted_date = request.POST.get("date", "").strip()
    destination = request.POST.get("destination", "").strip()
    message = request.POST.get("message", "").strip()

    # Validate required fields.
    errors: dict[str, str] = {}

    if not name:
        errors["name"] = "Name is required."

    if not email:
        errors["email"] = "Email is required."
    else:
        from django.core.validators import validate_email
        from django.core.exceptions import ValidationError

        try:
            validate_email(email)
        except ValidationError:
            errors["email"] = "Enter a valid email address."

    parsed_date = None

    if not submitted_date:
        errors["date"] = "Date is required."
    else:
        try:
            parsed_date = date.fromisoformat(submitted_date)
        except ValueError:
            errors["date"] = "Enter a valid date in YYYY-MM-DD format."

    if not destination:
        errors["destination"] = "Please select a destination."

    if not message:
        errors["message"] = "Message is required."

    if errors:
        return JsonResponse(
            {
                "success": False,
                "message": "Please correct the submitted data.",
                "errors": errors,
            },
            status=400,
        )

    # At this point, the submitted fields have passed basic validation.
    # Replace this section with model persistence or your own business logic.
    submitted_data = {
        "name": name,
        "email": email,
        "date": parsed_date.isoformat(),
        "destination": destination,
        "message": message,
    }

    print("Received test form submission: ", submitted_data)

    return JsonResponse(
        {
            "success": True,
            "message": "Your submission was received successfully.",
        },
        status=200,
    )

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

    html = renderer.render(tree, csrf_context={
        "csrf_token": get_token(request),
    })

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

    html = application.renderer.render(page.render_tree, design_context, request, csrf_context={
        "csrf_token": get_token(request),
    })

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

    html = application.renderer.render(page.render_tree, design_context, request, csrf_context={
        "csrf_token": get_token(request),
    })

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))


def test(request):
    application = apps.get_app_config("mcms").runtime

    page: Page = application.page_repository.get_by_path(path=request.path, status=PageStatus.PUBLISHED)
    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(page.render_tree, design_context, request, csrf_context={
        "csrf_token": get_token(request),
    })

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))