"""Mapping (mcms.design)."""

from mcms.design.models.theme import ThemeModel
from mcms.design.serialization.importer import JSONImporter
from mcms.design.theme import Theme


def theme_model_to_domain(theme_model: ThemeModel, importer: JSONImporter) -> Theme:
    """Return the :class:`Theme` stored in ``theme_model``."""
    return Theme(
        id=theme_model.id,
        identifier=theme_model.identifier,
        name=theme_model.name,
        description=theme_model.description,
        version=theme_model.version,
        author=theme_model.author,
        breakpoints=importer.import_breakpoints(theme_model.breakpoints),
        tokens=importer.import_tokens(theme_model.tokens),
        styles=importer.import_styles(theme_model.styles),
        metadata=importer.import_metadata(theme_model.metadata),
        animations=importer.import_animations(theme_model.animations),
        effects=importer.import_effects(theme_model.effects or {}),
    )
