"""
Templates that depend on a site, from packages above this layer.

The editor offers the built-in templates, the plugins' templates, and the
templates of providers registered here: the theme store registers one that
offers the templates of the site's theme (when it came from a theme
package). A provider takes a site id and returns ``key → ProvidedTemplate``;
keys contain ``:`` so they never clash with built-in or plugin templates.
"""

from __future__ import annotations

import logging
from collections.abc import Callable, Mapping
from dataclasses import dataclass

from mcms.core.exceptions import MCMSError
from mcms.templates.definition import TemplateDefinition

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class ProvidedTemplate:
    """A template, and what the editor says it comes from (``Business theme``)."""

    definition: TemplateDefinition
    source: str


type TemplateProvider = Callable[[int], Mapping[str, ProvidedTemplate]]

_providers: list[TemplateProvider] = []


def register_template_provider(provider: TemplateProvider) -> None:
    """Add a provider (once; registering it again does nothing)."""
    if provider not in _providers:
        _providers.append(provider)


def provided_templates(site_id: int | None) -> dict[str, ProvidedTemplate]:
    """Every provider's templates for ``site_id`` (none without a site)."""
    if site_id is None:
        return {}
    found: dict[str, ProvidedTemplate] = {}
    for provider in _providers:
        try:
            found.update(provider(site_id))
        except (MCMSError, ValueError, KeyError, TypeError) as error:
            # One broken provider never stops the editor.
            logger.error("Template provider %r failed: %s", provider, error)
    return found
