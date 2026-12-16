from datetime import date
from pathlib import Path

from django.apps import apps
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.middleware.csrf import get_token
from django.views.decorators.http import require_POST

from mcms.design import DesignContext
from mcms.design.theme import Theme
from mcms.layouts.layout import MCMSLayout
from mcms.pages import Page, PageStatus
from mcms.render.renderer import Renderer
from mcms.render.serialization import RenderTreeSerializer

from .sandbox import create_basic_page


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
        from django.core.exceptions import ValidationError
        from django.core.validators import validate_email

        try:
            validate_email(email)
        except ValidationError:
            errors["email"] = "Enter a valid email address."

    if not submitted_date:
        errors["date"] = "Date is required."
    else:
        try:
            date.fromisoformat(submitted_date)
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
    # submitted_data = {
    #     "name": name,
    #     "email": email,
    #     "date": parsed_date.isoformat(),
    #     "destination": destination,
    #     "message": message,
    # }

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
    renderer = Renderer(component_registry, data_config.data_context_executor)

    html = renderer.render(
        tree,
        csrf_context={
            "csrf_token": get_token(request),
        },
    )

    application = apps.get_app_config("mcms").runtime

    return application.configure_page(page_html=html, page_css=None)


distinction = ""

DEMO_LAYOUT_PATH = (
    Path(__file__).resolve().parent / "demo" / f"layout{distinction}.json"
)

DEMO_TREE_PATH = Path(__file__).resolve().parent / "demo" / f"site{distinction}.json"

DEMO_THEME_PATH = Path(__file__).resolve().parent / "demo" / f"theme{distinction}.json"


def demo(request):
    application = apps.get_app_config("mcms").runtime

    return HttpResponse(application.generate_page_html(request))


def demotest(request):
    application = apps.get_app_config("mcms").runtime

    layout = MCMSLayout(
        name="DemoTest Layout",
        identifier="demotest_layout",
        render_tree=application.serializer.from_file(DEMO_LAYOUT_PATH),
    )

    tree = application.serializer.from_file(DEMO_TREE_PATH)
    final_tree = application.layout_manager.join_layout_to_content(layout, tree)

    RenderTreeSerializer().to_file(
        final_tree, Path(__file__).resolve().parent / "demo" / "test.json"
    )

    design_context = application.design_manager.load_theme(DEMO_THEME_PATH)
    style_css = design_context.compile()

    html = application.renderer.render(
        final_tree,
        design_context,
        request,
        csrf_context={
            "csrf_token": get_token(request),
        },
    )

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))


def test(request):
    application = apps.get_app_config("mcms").runtime

    page: Page = application.page_repository.get_by_path(
        path=request.path, status=PageStatus.PUBLISHED
    )
    theme: Theme = application.theme_repository.get_active()

    design_context: DesignContext = application.design_manager.create_context(theme)
    style_css = design_context.compile()

    html = application.renderer.render(
        page.render_tree,
        design_context,
        request,
        csrf_context={
            "csrf_token": get_token(request),
        },
    )

    return HttpResponse(application.configure_page(page_html=html, page_css=style_css))
