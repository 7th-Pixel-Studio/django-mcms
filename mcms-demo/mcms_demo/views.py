"""Views for the demo site."""

from __future__ import annotations

from datetime import date

from django.http import HttpRequest, HttpResponse, JsonResponse
from django.views.decorators.http import require_POST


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

def viewer_fields(request):
    return {
        "tier": "gold" if request.user.get_username() == "member" else "free"
    }
