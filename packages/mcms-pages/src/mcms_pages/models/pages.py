"""
Django persistence models for MCMS pages.

The models in this module represent the persistence layer of
mcms_pages. They are deliberately separate from the Page domain object.

PageModel represents the persistent identity and routing information
of a page.

PageVersionModel represents an immutable snapshot of a page's content
at a particular point in time. A version owns the serialized
RenderTree belonging to that snapshot.
"""

from typing import Final

from django.db import models

from mcms_pages.enums import PageStatus


class PageModel(models.Model):
    """
    Persistent representation of an MCMS Page.

    PageModel stores information that identifies a page independently
    of any particular content version.

    Content itself is stored by PageVersionModel.
    """

    id: models.UUIDField = models.UUIDField(
        primary_key=True,
        editable=False,
        help_text="Unique identifier for the page.",
    )

    identifier: models.CharField = models.CharField(
        max_length=100,
        unique=True,
        help_text="Stable application-level identifier for the page.",
    )

    title: models.CharField = models.CharField(
        max_length=255,
        help_text="Human-readable page title.",
    )

    slug: models.SlugField = models.SlugField(
        max_length=255,
        help_text="URL slug identifying the page.",
    )

    path: models.CharField = models.CharField(
        max_length=512,
        unique=True,
        help_text="Absolute URL path used to address the page.",
    )

    layout: models.TextField = models.TextField(
        max_length=256, null=True, default=None, help_text="Layout Identifier"
    )

    created_at: models.DateTimeField = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which the page was created.",
    )

    updated_at: models.DateTimeField = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp at which the page was last modified.",
    )

    class Meta:
        """
        Metadata describing the PageModel database table.
        """

        verbose_name = "Page"
        verbose_name_plural = "Pages"

        db_table: Final[str] = "mcms_pages_page"

        ordering: Final[tuple[str, ...]] = ("path",)

    def __str__(self) -> str:
        """
        Return a human-readable representation of the page.
        """

        return self.path


class PageVersionModel(models.Model):
    """
    Persistent snapshot of an MCMS page.

    A PageVersionModel contains the complete content state of a page
    at a particular point in time.

    The RenderTree is stored as JSON using the serialization format
    defined by mcms_render.
    """

    id : models.UUIDField= models.UUIDField(
        primary_key=True,
        editable=False,
        help_text="Unique identifier for this page version.",
    )

    page: models.ForeignKey = models.ForeignKey(
        PageModel,
        on_delete=models.CASCADE,
        related_name="versions",
        help_text="Page to which this version belongs.",
    )

    version_number: models.PositiveIntegerField = models.PositiveIntegerField(
        help_text="Sequential version number within the page.",
    )

    status: models.CharField = models.CharField(
        max_length=32,
        choices=[(status.value, status.value) for status in PageStatus],
        help_text="Lifecycle status of this page version.",
    )

    metadata: models.JSONField = models.JSONField(
        default=dict,
        blank=True,
        help_text="Arbitrary metadata associated with this version.",
    )

    render_tree: models.JSONField = models.JSONField(
        help_text="Serialized RenderTree representing this version.",
    )

    created_at: models.DateTimeField = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which this version was created.",
    )

    published_at: models.DateTimeField = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp at which this version was published.",
    )

    class Meta:
        """
        Metadata describing the PageVersionModel database table.
        """

        db_table: Final[str] = "mcms_pages_page_version"

        ordering: Final[tuple[str, ...]] = (
            "page",
            "-version_number",
        )

        constraints: Final[list[models.BaseConstraint]] = [
            models.UniqueConstraint(
                fields=("page", "version_number"),
                name="mcms_pages_unique_page_version",
            ),
            models.UniqueConstraint(
                fields=("page",),
                condition=models.Q(status=PageStatus.DRAFT.value),
                name="mcms_pages_one_draft_per_page",
            ),
            models.UniqueConstraint(
                fields=("page",),
                condition=models.Q(status=PageStatus.PUBLISHED.value),
                name="mcms_pages_one_published_per_page",
            ),
        ]

    def __str__(self) -> str:
        """
        Return a human-readable representation of the version.
        """

        return f"{self.page.identifier} v{self.version_number}"
