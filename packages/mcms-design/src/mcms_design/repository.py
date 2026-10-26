from uuid import UUID

from django.db import transaction

from mcms_design.serialization.importer import JSONImporter
from mcms_design.serialization.exporter import JSONExporter

from mcms_design.theme import Theme
from mcms_design.models.theme import ThemeModel

from mcms_design.mapping import theme_model_to_domain
from mcms_design.exceptions import ThemeRepositoryError

from django.utils import timezone

class ThemeRepository:
    """
    Repository responsible for persisting and retrieving MCMS themes
    """

    def __init__(self, importer: JSONImporter, exporter: JSONExporter):
        self.importer = importer
        self.exporter = exporter

    def get(
        self,
        *,
        identifier: str
    ) -> Theme:
        theme_model = ThemeModel.objects.get(
            identifier=identifier
        )

        theme = theme_model_to_domain(theme_model, self.importer)

        if not theme:
            raise ThemeRepositoryError(
                f"ThemeModel with identifier {identifier} Does not Exist"
            )

        return theme

    def get_default(
        self,
    ) -> Theme:
        return self.get(identifier="default")
        

    def get_by_id(
        self,
        *,
        theme_id: UUID
    ) -> Theme:
        theme_model = ThemeModel.objects.get(
            id=theme_id
        )

        theme = theme_model_to_domain(theme_model, self.importer)

        if not theme:
            raise ThemeRepositoryError(
                f"ThemeModel with ID {theme_id} Does not Exist"
            )

        return theme

    def get_active(self) -> Theme:
        theme_model = ThemeModel.objects.filter(active=True).first()

        theme = theme_model_to_domain(theme_model, self.importer)

        if not theme:
            raise ThemeRepositoryError(
                f"There is no Active Theme"
            )

        return theme

    @transaction.atomic
    def create(
        self,
        theme: Theme
    ) -> Theme:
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
            effects={},
            animations={},
        )

        return theme, theme_model

    @transaction.atomic
    def update_theme(
        self,
        theme_id,
        theme: Theme
    ) -> Theme:
        ThemeModel.objects.filter(id=theme_id).update(
            name=theme.name,
            description=theme.description,
            version=theme.version,
            author=theme.author,
            breakpoints=self.exporter.export_breakpoints(theme),
            tokens=self.exporter.export_tokens(theme),
            styles=self.exporter.export_styles(theme),
            metadata=self.exporter.export_metadata(theme),
        )

        return theme

    @transaction.atomic
    def set_active(
        self,
        theme_id: UUID
    ) -> Theme:
        ThemeModel.objects.filter(active=True).update(
            active=False
        )

        ThemeModel.objects.filter(id=theme_id).update(
            active=True
        )

        return self.get_active()
    
    @transaction.atomic
    def delete_theme(
        self,
        theme: Theme
    ) -> Theme:
        ThemeModel.objects.filter(id=theme.id).update(
            deleted_at=timezone.now()
        )

        return theme
