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

Built-in protection:

- the CSRF token, rendered into every POST form;
- a spam trap (``mcms_website``), also rendered into every POST form, hidden
  from people: bots fill it in, and such a submission is dropped quietly;
- a limit on submissions per visitor (``MCMS_FORMS_RATE_LIMIT``: 5 in 10
  minutes by default, per site), answered with status 429;
- limits on the number and size of fields.

After a handler accepts a submission, MCMS e-mails it to the site's
notification addresses (Site settings, or ``MCMS_FORMS_NOTIFY_EMAILS``), if
any. In the browser, the bundled ``mcms_form`` plugin sends POST forms and
fires ``mcms:form:submit``, ``mcms:form:success`` and ``mcms:form:error``
events: plugin scripts hook into submissions there.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field

from django.conf import settings
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.core.validators import validate_email
from django.http import HttpRequest

from mcms.core.constants import FORM_HONEYPOT_FIELD
from mcms.core.registry import Registry

logger = logging.getLogger(__name__)

#: The honeypot field: hidden from people, filled in by bots.
HONEYPOT_FIELD = FORM_HONEYPOT_FIELD
#: Fields the handlers never see.
RESERVED_FIELDS = frozenset({"csrfmiddlewaretoken", "form", "next", HONEYPOT_FIELD})
#: Default limit: this many submissions per visitor and site …
DEFAULT_RATE_LIMIT = (5, 600)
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


# --- Limit on submissions -----------------------------------------------------


def rate_limit() -> tuple[int, int]:
    """
    Return ``(submissions, seconds)`` from ``MCMS_FORMS_RATE_LIMIT``.

    ``None`` or a count of 0 turns the limit off (returned as ``(0, 0)``).
    """
    value = getattr(settings, "MCMS_FORMS_RATE_LIMIT", DEFAULT_RATE_LIMIT)
    if not value:
        return (0, 0)
    count, seconds = value
    return (max(int(count), 0), max(int(seconds), 1))


def client_ip(request: HttpRequest) -> str:
    """
    Return the visitor's address.

    ``REMOTE_ADDR``, unless ``MCMS_FORMS_CLIENT_IP_HEADER`` names the header
    a trusted proxy sets (``X-Forwarded-For``: its first address). Set it only
    behind such a proxy: visitors can send the header themselves.
    """
    header = getattr(settings, "MCMS_FORMS_CLIENT_IP_HEADER", "")
    if header:
        forwarded = request.headers.get(header, "")
        first = forwarded.split(",")[0].strip()
        if first:
            return first[:100]
    return str(request.META.get("REMOTE_ADDR") or "unknown")[:100]


def over_rate_limit(request: HttpRequest, site_id: int) -> bool:
    """
    Count this submission; return whether the visitor sent too many.

    Counted in Django's cache, per site and visitor address, over a window
    of ``seconds`` that starts with the first submission. With several
    server processes, the cache must be shared (Redis, Memcached, database)
    for the limit to hold.
    """
    count, seconds = rate_limit()
    if count <= 0:
        return False
    key = f"mcms:forms:{site_id}:{client_ip(request)}"
    if cache.add(key, 1, timeout=seconds):
        return False
    try:
        sent = cache.incr(key)
    except ValueError:  # expired between add() and incr()
        cache.add(key, 1, timeout=seconds)
        return False
    return int(sent) > count


# --- E-mail notification ------------------------------------------------------


def notification_addresses(site_id: int) -> list[str]:
    """
    Return where to e-mail the site's submissions.

    The site's own addresses (Site settings), else ``MCMS_FORMS_NOTIFY_EMAILS``;
    invalid addresses are left out.
    """
    from mcms.sites.services import form_notification_emails

    addresses = form_notification_emails(site_id) or list(
        getattr(settings, "MCMS_FORMS_NOTIFY_EMAILS", []) or []
    )
    valid: list[str] = []
    for address in addresses:
        try:
            validate_email(address)
        except Exception:
            continue
        valid.append(address)
    return valid


def notify(submission: FormSubmission, site_name: str) -> bool:
    """
    E-mail ``submission`` to the site's notification addresses.

    Returns whether a message was sent (``False`` when there is nobody to
    tell). Raises what the mail backend raises; the caller reports it.
    The visitor's ``email`` field, when valid, becomes the Reply-To.
    """
    recipients = notification_addresses(submission.site_id)
    if not recipients:
        return False
    lines = [
        f"A form was sent on {site_name}.",
        "",
        f"Form: {submission.form}",
        f"Page: {submission.page_path or '(unknown)'}",
        "",
    ]
    for name, value in submission.data.items():
        shown = ", ".join(value) if isinstance(value, list) else value
        lines.append(f"{name}: {shown}")
    reply_to: list[str] = []
    visitor = submission.data.get("email")
    if isinstance(visitor, str):
        try:
            validate_email(visitor)
            reply_to = [visitor]
        except Exception:
            reply_to = []
    # One line, short: a subject never carries the visitor's text.
    subject = f"[{site_name}] New '{submission.form}' form submission"
    EmailMessage(
        subject=" ".join(subject.split())[:200],
        body="\n".join(lines),
        to=recipients,
        reply_to=reply_to,
    ).send()
    return True


#: The handlers of this installation.
form_handlers = FormHandlerRegistry()
form_handlers.register("store", store_submission)
