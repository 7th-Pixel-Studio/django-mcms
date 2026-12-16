"""
Definitions of the MCMS settings: name, type, default and validation.

``mcms.core.settings`` reads settings through these definitions, and
``mcms.core.checks`` reports invalid or deprecated values at start-up.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from types import MappingProxyType
from typing import Any

from mcms.core.validators import validate_bool, validate_int, validate_str


@dataclass(frozen=True, slots=True)
class SettingDefinition:
    """
    Defines a single MCMS setting.
    """

    default: Any
    validator: Callable[[str, Any], Any]
    description: str
    since: str

    required: bool = False

    deprecated: bool = False
    removed_in: str | None = None

    check: bool = True


SETTING_DEFINITIONS = MappingProxyType(
    {
        "SITE_NAME": SettingDefinition(
            default="MCMS",
            validator=validate_str,
            description="Name of the website.",
            since="0.1.0",
            required=True,
        ),
        "ENABLE_CACHE": SettingDefinition(
            default=True,
            validator=validate_bool,
            since="0.1.0",
            description="Enable framework caching.",
        ),
        "PAGE_TITLE": SettingDefinition(
            default="{title} | {site}",
            validator=validate_str,
            since="0.1.0",
            description=(
                "Format of page titles: {title} is the page title, {site} the "
                "site name (only the page title is used when the site has no name)."
            ),
        ),
        "JSON_INDENT": SettingDefinition(
            default=4,
            validator=lambda n, v: validate_int(
                n,
                v,
                minimum=0,
            ),
            since="0.1.0",
            description="Indentation used when exporting JSON.",
        ),
    }
)
