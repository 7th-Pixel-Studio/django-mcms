"""
Form handlers: what happens when a visitor sends a form on a page.

A page's form posts to ``/forms/<handler>/`` (set the Form component's
``action`` to that and its ``method`` to ``post``). Name the form with a hidden
``form`` field if one handler serves several forms. The built-in handler
``store`` saves submissions; they are listed in the admin under "Form
submissions". Register your own in an ``AppConfig.ready()``::

    from mcms.pages.forms import FormResult, form_handlers

    def send_to_crm(request, submission):
        crm.add_lead(submission.data["email"])
        return FormResult(message="Thanks, we will be in touch.")

    form_handlers.register("crm", send_to_crm)

After a handler runs, a request from JavaScript (``Accept: application/json``)
gets JSON ``{"ok": ..., "message": ..., "errors": {...}}``; a normal form post is
redirected to the form's ``next`` field (a path on this site), or back to the
page, with ``?form=sent`` or ``?form=error`` added.

Built-in protection: the CSRF token (rendered into POST forms), a honeypot
field (``website``: real visitors leave it empty, so a filled one is silently
dropped), and limits on the number and size of fields.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from django.http import HttpRequest

from mcms.core.registry import Registry

#: Fields the handlers never see.
RESERVED_FIELDS = frozenset({"csrfmiddlewaretoken", "form", "next", "website"})
#: The honeypot field: hidden from people, filled in by bots.
HONEYPOT_FIELD = "website"
#: Most fields one submission may have.
MAX_FIELDS = 50
#: Longest value of one field, in characters.
MAX_VALUE_LENGTH = 5000


@dataclass(frozen=True, slots=True)
class FormSubmission:
    """A cleaned submission: the form's name, its fields, and where it came from."""

    form: str
    data: Mapping[str, str | list[str]]
    site_id: int
    page_path: str


@dataclass(frozen=True, slots=True)
class FormResult:
    """What a handler reports back."""

    ok: bool = True
    message: str = "Thank you. Your message was sent."
    #: Field name → problem, shown next to the field by JavaScript forms.
    errors: Mapping[str, str] = field(default_factory=dict)


FormHandler = Callable[[HttpRequest, FormSubmission], FormResult]


class FormHandlerRegistry(Registry[FormHandler]):
    """Form handlers by name; the name is the last part of ``/forms/<name>/``."""


def store_submission(request: HttpRequest, submission: FormSubmission) -> FormResult:
    """Built-in handler ``store``: save the submission for the admin."""
    from mcms.pages.models.forms import FormSubmissionModel

    FormSubmissionModel.objects.create(
        site_id=submission.site_id,
        form=submission.form,
        page_path=submission.page_path,
        data=dict(submission.data),
    )
    return FormResult()


#: The handlers of this installation.
form_handlers = FormHandlerRegistry()
form_handlers.register("store", store_submission)
