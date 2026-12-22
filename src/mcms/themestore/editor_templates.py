"""
The templates of store themes, offered in the editor.

On a site whose theme was installed from a theme package, the editor offers
that package's templates (``theme:<identifier>/<template>``), named after
the theme. Registered with :mod:`mcms.templates.providers` when the app is
ready.
"""

from __future__ import annotations

from mcms.render.serialization import RenderTreeSerializer
from mcms.runtime import get_runtime
from mcms.templates.definition import TemplateDefinition
from mcms.templates.enums import TemplateKind
from mcms.templates.providers import ProvidedTemplate
from mcms.themestore.models import StoreThemeModel
from mcms.themestore.package import templates_from_data

#: Definitions already built, by (install id, package digest).
_built: dict[tuple[int, str], dict[str, ProvidedTemplate]] = {}


def theme_templates(site_id: int) -> dict[str, ProvidedTemplate]:
    """The templates of the site's theme, if it came from a theme package."""
    theme = get_runtime().active_theme(site_id)
    install = (
        StoreThemeModel.objects.filter(theme__identifier=theme.identifier)
        .only("id", "sha256", "store_identifier", "package")
        .first()
    )
    if install is None:
        return {}
    key = (install.pk, install.sha256)
    if key not in _built:
        serializer = RenderTreeSerializer()
        source = f"{install.package.get('name') or install.store_identifier} theme"
        _built[key] = {
            f"theme:{install.store_identifier}/{item.identifier}": ProvidedTemplate(
                TemplateDefinition(
                    identifier=item.identifier,
                    name=item.name,
                    kind=TemplateKind(item.kind),
                    tree=serializer.deserialize(item.tree),
                    description=item.description,
                ),
                source,
            )
            for item in templates_from_data(install.package)
        }
    return _built[key]
