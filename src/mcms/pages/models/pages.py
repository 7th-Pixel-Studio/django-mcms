"""
Django persistence models for MCMS pages.

The models in this module represent the persistence layer of
mcms.pages. They are deliberately separate from the Page domain object.

PageModel represents the persistent identity and routing information
of a page.

PageVersionModel represents an immutable snapshot of a page's content
at a particular point in time. A version owns the serialized
RenderTree belonging to that snapshot.
"""

from django.contrib.sites.models import Site
from django.db import models

from mcms.core.models.fields import OrderedJSONField
from mcms.pages.enums import PageStatus


class PageModel(models.Model):
    """
    Persistent representation of an MCMS Page.

    PageModel stores information that identifies a page independently
    of any particular content version.

    Content itself is stored by PageVersionModel.
    """

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        help_text="Unique identifier for the page.",
    )

    site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name="mcms_pages",
        help_text="The site this page belongs to.",
    )

    identifier = models.CharField(
        max_length=100,
        help_text="Stable identifier for the page, unique within its site.",
    )

    title = models.CharField(
        max_length=255,
        help_text="Human-readable page title.",
    )

    slug = models.SlugField(
        max_length=255,
        help_text="URL slug identifying the page.",
    )

    path = models.CharField(
        max_length=512,
        help_text=(
            "Absolute URL path of the page, unique within its site. Parts in "
            "angle brackets are parameters: /blog/<slug>/ serves /blog/hello/ "
            "with --url.slug-- = 'hello'. Use <int:id> for numbers only."
        ),
    )

    description = models.TextField(
        max_length=300,
        blank=True,
        default="",
        help_text="Meta description: a sentence or two shown by search engines.",
    )

    language = models.CharField(
        max_length=35,
        blank=True,
        default="",
        help_text=(
            "Language of the page as a BCP 47 tag, e.g. 'en' or 'fr-CA'. "
            "Empty means the site's LANGUAGE_CODE."
        ),
    )

    noindex = models.BooleanField(
        default=False,
        help_text="Ask search engines not to index this page, and leave it out of the sitemap.",
    )

    access = models.JSONField(
        default=dict,
        blank=True,
        help_text=(
            "Who may see the page (mcms.core.access.PageAccess); empty for everyone."
        ),
    )

    # NULL means "no layout"; an empty string would be a layout identifier.
    layout = models.TextField(  # noqa: DJ001
        max_length=256, null=True, default=None, help_text="Layout identifier."
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which the page was created.",
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Timestamp at which the page was last modified.",
    )

    class Meta:
        """
        Metadata describing the PageModel database table.
        """

        verbose_name = "Page"
        verbose_name_plural = "Pages"

        db_table = "mcms_pages_page"

        ordering = ("site", "path")

        constraints = [
            models.UniqueConstraint(
                fields=["site", "path"], name="mcms_pages_unique_path_per_site"
            ),
            models.UniqueConstraint(
                fields=["site", "identifier"],
                name="mcms_pages_unique_identifier_per_site",
            ),
        ]

    def __str__(self) -> str:
        """
        Return a human-readable representation of the page.
        """

        return str(self.path)

    def clean(self) -> None:
        """Check the path (used by the admin form)."""
        from django.core.exceptions import ValidationError

        from mcms.pages.exceptions import PageValidationError
        from mcms.pages.routing import validate_path_pattern

        super().clean()
        if self.path and not self.path.startswith("/"):
            raise ValidationError({"path": "The path must begin with '/'."})
        try:
            validate_path_pattern(self.path or "")
        except PageValidationError as error:
            raise ValidationError({"path": str(error)}) from error


class PageVersionModel(models.Model):
    """
    Persistent snapshot of an MCMS page.

    A PageVersionModel contains the complete content state of a page
    at a particular point in time.

    The RenderTree is stored as JSON using the serialization format
    defined by mcms.render.
    """

    id = models.UUIDField(
        primary_key=True,
        editable=False,
        help_text="Unique identifier for this page version.",
    )

    page = models.ForeignKey(
        PageModel,
        on_delete=models.CASCADE,
        related_name="versions",
        help_text="Page to which this version belongs.",
    )

    version_number = models.PositiveIntegerField(
        help_text="Sequential version number within the page.",
    )

    status = models.CharField(
        max_length=32,
        choices=[(status.value, status.value) for status in PageStatus],
        help_text="Lifecycle status of this page version.",
    )

    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Arbitrary metadata associated with this version.",
    )

    render_tree = OrderedJSONField(
        help_text="Serialized RenderTree representing this version.",
    )

    search_text = models.TextField(
        blank=True,
        default="",
        editable=False,
        help_text="Text of the components, stored when published, for site search.",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Timestamp at which this version was created.",
    )

    published_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Timestamp at which this version was published.",
    )

    class Meta:
        """
        Metadata describing the PageVersionModel database table.
        """

        db_table = "mcms_pages_page_version"

        ordering = (
            "page",
            "-version_number",
        )

        constraints = [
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
