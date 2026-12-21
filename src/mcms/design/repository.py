"""Repository (mcms.design)."""

from uuid import UUID

from django.db import transaction
from django.utils import timezone

from mcms.design.exceptions import ThemeRepositoryError
from mcms.design.mapping import theme_model_to_domain
from mcms.design.models.theme import ThemeModel
from mcms.design.serialization.exporter import JSONExporter
from mcms.design.serialization.importer import JSONImporter
from mcms.design.theme import Theme


class ThemeRepository:
    """
    Repository responsible for persisting and retrieving MCMS themes
    """

    def __init__(self, importer: JSONImporter, exporter: JSONExporter):
        self.importer = importer
        self.exporter = exporter

    def get(self, *, identifier: str) -> Theme:
        """Return the theme with ``identifier``; raise ``ThemeRepositoryError`` if none."""
        # filter().first() so a missing theme raises the documented
        # ThemeRepositoryError rather than ThemeModel.DoesNotExist.
        theme_model = ThemeModel.objects.filter(identifier=identifier).first()
        if theme_model is None:
            raise ThemeRepositoryError(
                f"No theme exists with the identifier {identifier!r}."
            )

        theme = theme_model_to_domain(theme_model, self.importer)

        return theme

    def get_default(
        self,
    ) -> Theme:
        """Return the theme with identifier ``default``."""
        return self.get(identifier="default")

    def get_by_id(self, *, theme_id: UUID) -> Theme:
        """Return the theme with ``theme_id``; raise ``ThemeRepositoryError`` if none."""
        theme_model = ThemeModel.objects.filter(id=theme_id).first()
        if theme_model is None:
            raise ThemeRepositoryError(f"No theme exists with the id {theme_id}.")

        theme = theme_model_to_domain(theme_model, self.importer)

        return theme

    def get_active(self) -> Theme:
        """Return the active theme; raise ``ThemeRepositoryError`` if none is active."""
        theme_model = ThemeModel.objects.filter(active=True).first()
        if theme_model is None:
            raise ThemeRepositoryError("No theme is marked active.")

        theme = theme_model_to_domain(theme_model, self.importer)

        return theme

    @transaction.atomic
    def create(self, theme: Theme) -> tuple[Theme, ThemeModel]:
        """Store ``theme``; return it and its model."""
        theme_model = ThemeModel.objects.create(
            id=theme.id,
            identifier=theme.identifier,
            name=theme.name,
            description=theme.description,
            version=theme.version,
            author=theme.author,
            breakpoints=self.exporter.export_breakpoints(theme),
            tokens=self.exporter.export_tokens(theme),
            styles=self.exporter.export_styles(theme),
            metadata=self.exporter.export_metadata(theme),
            effects=self.exporter.export_effects(theme),
            animations=self.exporter.export_animations(theme),
        )

        return theme, theme_model

    @transaction.atomic
    def update_theme(self, theme_id: UUID, theme: Theme) -> Theme:
        """Replace the stored contents of theme ``theme_id`` with ``theme``."""
        ThemeModel.objects.filter(id=theme_id).update(
            name=theme.name,
            description=theme.description,
            version=theme.version,
            author=theme.author,
            breakpoints=self.exporter.export_breakpoints(theme),
            tokens=self.exporter.export_tokens(theme),
            styles=self.exporter.export_styles(theme),
            metadata=self.exporter.export_metadata(theme),
            animations=self.exporter.export_animations(theme),
            effects=self.exporter.export_effects(theme),
        )

        return theme

    @transaction.atomic
    def set_active(self, theme_id: UUID) -> Theme:
        """Make theme ``theme_id`` the only active theme and return it."""
        ThemeModel.objects.filter(active=True).update(active=False)

        ThemeModel.objects.filter(id=theme_id).update(active=True)

        return self.get_active()

    @transaction.atomic
    def delete_theme(self, theme: Theme) -> Theme:
        """Mark ``theme`` as deleted (soft delete) and return it."""
        ThemeModel.objects.filter(id=theme.id).update(deleted_at=timezone.now())

        return theme
