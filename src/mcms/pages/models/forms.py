"""Form submissions stored by the built-in ``store`` form handler."""

from __future__ import annotations

from django.contrib.sites.models import Site
from django.db import models

from mcms.core.models.fields import OrderedJSONField


class FormSubmissionModel(models.Model):
    """One submission of a form on a page."""

    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_form_submissions",
        help_text="The site the form was sent from.",
    )
    form = models.CharField(
        max_length=100, help_text="The form's name (the 'form' field), e.g. contact."
    )
    page_path = models.CharField(
        max_length=512, blank=True, default="", help_text="Page the form was on."
    )
    # Ordered on every database: the fields in the order they were sent.
    data = OrderedJSONField(default=dict, help_text="The submitted fields.")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        """Table and ordering."""

        db_table = "mcms_pages_form_submission"
        verbose_name = "Form submission"
        verbose_name_plural = "Form submissions"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        """Return the form name and time."""
        return f"{self.form} ({self.created_at:%Y-%m-%d %H:%M})"
