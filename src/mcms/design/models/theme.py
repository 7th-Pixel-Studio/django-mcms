"""Theme (mcms.design.models)."""

import uuid

from django.db import models

from mcms.core.models.fields import OrderedJSONField


class ThemeModel(models.Model):
    """A stored theme: metadata plus tokens, styles, breakpoints and animations as JSON."""

    # default=uuid.uuid4 (the function, not uuid.uuid4()): called once per row.
    # With the parentheses every theme got the same id, generated at import time.
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    identifier = models.TextField(unique=True)
    name = models.TextField()
    description = models.TextField()
    version = models.TextField()
    author = models.TextField()

    # Ordered on every database: styles become CSS rules in this order (O7).
    breakpoints = OrderedJSONField()
    tokens = OrderedJSONField()
    styles = OrderedJSONField()
    metadata = OrderedJSONField()

    effects = OrderedJSONField(null=True)
    animations = OrderedJSONField(null=True)

    active = models.BooleanField(default=False)

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which the page was created.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp at which the page was last modified.",
    )

    deleted_at = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        help_text="Timestamp at which the page was last modified.",
    )

    class Meta:
        """Model options."""

        verbose_name = "Theme"
        verbose_name_plural = "Themes"

        db_table = "mcms_design_theme"

    def __str__(self) -> str:
        """Return the identifier."""
        return self.identifier
