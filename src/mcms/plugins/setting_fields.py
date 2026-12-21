"""
Plugin settings (M13a): what a plugin's ``plugin.json`` declares under
``"settings"``, built from MCMS content fields (:mod:`mcms.content.fields`).

::

    "settings": {
      "message": {"type": "long_text", "label": "Message",
                  "default": "We use cookies.", "max_length": 500},
      "position": {"type": "choice", "default": "bottom",
                   "choices": [{"value": "bottom", "label": "Bottom"},
                               {"value": "top", "label": "Top"}]},
      "background": {"type": "color", "default": "#111827"}
    }

Every value is sent to visitors' browsers (in the page, as data, and as
CSS variables for colours and numbers), so settings hold nothing secret:
names that look like a secret (``password``, ``token``…) are refused.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, datetime, time
from typing import Any, Final

from mcms.content.exceptions import ContentError
from mcms.content.fields.base import Field
from mcms.content.fields.boolean import BooleanField
from mcms.content.fields.numeric.float import FloatField
from mcms.content.fields.numeric.integer import IntegerField
from mcms.content.fields.selection.base import Choice
from mcms.content.fields.selection.choice import ChoiceField
from mcms.content.fields.string.color import ColorField
from mcms.content.fields.string.email import EmailField
from mcms.content.fields.string.long_text import LongTextField
from mcms.content.fields.string.text import TextField
from mcms.content.fields.string.url import URLField
from mcms.content.fields.temporal.date import DateField
from mcms.content.fields.temporal.datetime import DateTimeField
from mcms.content.fields.temporal.time import TimeField
from mcms.plugins.exceptions import PluginManifestError

#: The content field types a setting may have, by their identifier.
SETTING_TYPES: Final[dict[str, type[Field]]] = {
    "text": TextField,
    "long_text": LongTextField,
    "integer": IntegerField,
    "float": FloatField,
    "boolean": BooleanField,
    "choice": ChoiceField,
    "color": ColorField,
    "url": URLField,
    "email": EmailField,
    "date": DateField,
    "time": TimeField,
    "datetime": DateTimeField,
}

#: Types whose values also become CSS custom properties.
CSS_TYPES: Final[frozenset[str]] = frozenset({"color", "integer", "float"})

#: Setting names: lowercase letters, digits and ``_``, starting with a letter.
NAME_PATTERN: Final[re.Pattern[str]] = re.compile(r"^[a-z][a-z0-9_]{0,39}$")

#: Names that look like they would hold a secret (settings are public).
SECRET_NAME: Final[re.Pattern[str]] = re.compile(
    r"pass(word|wd)?|secret|token|api_?key|private|credential"
)

#: Most settings one plugin may declare.
MAX_SETTINGS: Final[int] = 40

#: Longest label and help text.
MAX_LABEL_LENGTH: Final[int] = 100
MAX_HELP_LENGTH: Final[int] = 500

#: Longest text value, unless the setting says less.
MAX_TEXT_LENGTH: Final[int] = 5000

#: Most choices of a choice setting.
MAX_CHOICES: Final[int] = 100

#: The keys a setting may have, besides ``type``.
COMMON_KEYS: Final[frozenset[str]] = frozenset(
    {"type", "label", "help_text", "default", "required"}
)
EXTRA_KEYS: Final[dict[str, frozenset[str]]] = {
    "text": frozenset({"max_length"}),
    "long_text": frozenset({"max_length"}),
    "url": frozenset({"max_length"}),
    "email": frozenset({"max_length"}),
    "integer": frozenset({"minimum", "maximum"}),
    "float": frozenset({"minimum", "maximum"}),
    "choice": frozenset({"choices"}),
}


@dataclass(frozen=True, slots=True)
class PluginSetting:
    """One setting of a plugin: its content field and how it is shown."""

    name: str
    type: str
    field: Field
    label: str
    help_text: str
    #: The value used until a site sets one (already checked; JSON form).
    default: Any
    required: bool
    #: ``(value, label)`` pairs of a choice setting.
    choices: tuple[tuple[Any, str], ...] = ()
    minimum: float | None = None
    maximum: float | None = None
    max_length: int | None = None

    @property
    def css(self) -> bool:
        """Whether the value is also a CSS custom property."""
        return self.type in CSS_TYPES

    def clean(self, value: Any) -> Any:
        """
        Return ``value`` checked by the setting's field, in its JSON form.

        Empty values (``None``, ``""``) are ``None``. Dates and times are
        ISO text.

        Raises
        ------
        ValueError
            If the value is not valid; the message says why.
        """
        if value is None or value == "":
            if self.required:
                raise ValueError(f"'{self.label}' is required.")
            return None
        try:
            converted = self.field.to_python(value)
            if (
                self.type == "float"
                and isinstance(converted, int)
                and not isinstance(converted, bool)
            ):
                converted = float(converted)
            self.field.validate(converted)
        except (ContentError, TypeError, ValueError) as error:
            raise ValueError(str(error)) from error
        if isinstance(converted, float) and not math.isfinite(converted):
            raise ValueError(f"'{self.label}' must be a finite number.")
        if isinstance(converted, (datetime, date, time)):
            return converted.isoformat()
        return converted


def parse_settings(data: Any) -> tuple[PluginSetting, ...]:
    """
    Read a manifest's ``"settings"`` object.

    Raises
    ------
    PluginManifestError
        If it is not valid; the message names the setting.
    """
    if data is None:
        return ()
    if not isinstance(data, Mapping):
        raise PluginManifestError("'settings' must be an object of settings by name.")
    if len(data) > MAX_SETTINGS:
        raise PluginManifestError(f"A plugin has at most {MAX_SETTINGS} settings.")
    return tuple(_parse(name, spec) for name, spec in data.items())


def _parse(name: Any, spec: Any) -> PluginSetting:
    if not isinstance(name, str) or not NAME_PATTERN.fullmatch(name):
        raise PluginManifestError(
            f"Setting name {name!r}: use lowercase letters, digits and _, "
            "starting with a letter (at most 40 characters)."
        )
    if SECRET_NAME.search(name):
        raise PluginManifestError(
            f"Setting {name!r} looks like a secret. Plugin settings are sent to "
            "visitors' browsers, so they cannot hold passwords, tokens or keys."
        )
    if not isinstance(spec, Mapping):
        raise PluginManifestError(f"Setting {name!r} must be an object.")
    kind = spec.get("type")
    if kind not in SETTING_TYPES:
        raise PluginManifestError(
            f"Setting {name!r}: 'type' must be one of {', '.join(SETTING_TYPES)}."
        )
    unknown = set(spec) - COMMON_KEYS - EXTRA_KEYS.get(kind, frozenset())
    if unknown:
        raise PluginManifestError(
            f"Setting {name!r} has keys a {kind} setting does not take: "
            f"{', '.join(sorted(unknown))}."
        )
    label = (
        _text(spec, "label", name, MAX_LABEL_LENGTH)
        or name.replace("_", " ").capitalize()
    )
    help_text = _text(spec, "help_text", name, MAX_HELP_LENGTH)
    required = spec.get("required", False)
    if not isinstance(required, bool):
        raise PluginManifestError(
            f"Setting {name!r}: 'required' must be true or false."
        )

    keywords: dict[str, Any] = {}
    max_length = None
    minimum = maximum = None
    choices: tuple[tuple[Any, str], ...] = ()
    if kind in ("text", "long_text", "url", "email"):
        max_length = _number(
            spec, "max_length", name, whole=True, default=MAX_TEXT_LENGTH
        )
        if max_length is not None and not 1 <= max_length <= MAX_TEXT_LENGTH:
            raise PluginManifestError(
                f"Setting {name!r}: 'max_length' must be from 1 to {MAX_TEXT_LENGTH}."
            )
        keywords["max_length"] = max_length
    if kind == "url":
        # Site paths (/shop/), #parts and mailto: as well as full addresses.
        keywords["allow_relative_urls"] = True
    if kind in ("integer", "float"):
        whole = kind == "integer"
        minimum = _number(spec, "minimum", name, whole=whole)
        maximum = _number(spec, "maximum", name, whole=whole)
        if minimum is not None and maximum is not None and minimum > maximum:
            raise PluginManifestError(
                f"Setting {name!r}: 'minimum' is above 'maximum'."
            )
        keywords.update(minimum=minimum, maximum=maximum)
    if kind == "choice":
        choices = _choices(spec.get("choices"), name)
        keywords["choices"] = [
            Choice(value=value, label=text) for value, text in choices
        ]

    field = SETTING_TYPES[kind](name=name, label=label, help_text=help_text, **keywords)
    setting = PluginSetting(
        name=name,
        type=kind,
        field=field,
        label=label,
        help_text=help_text,
        default=None,
        required=False,
        choices=choices,
        minimum=minimum,
        maximum=maximum,
        max_length=max_length,
    )
    try:
        default = setting.clean(spec.get("default"))
    except ValueError as error:
        raise PluginManifestError(
            f"Setting {name!r}: the default is not valid: {error}"
        ) from error
    if (
        kind == "choice"
        and default is not None
        and default not in [v for v, _ in choices]
    ):
        raise PluginManifestError(
            f"Setting {name!r}: the default is not one of the choices."
        )
    if required and default is None:
        raise PluginManifestError(
            f"Setting {name!r} is required, so it needs a default (sites start with it)."
        )
    return PluginSetting(
        name=name,
        type=kind,
        field=field,
        label=label,
        help_text=help_text,
        default=default,
        required=required,
        choices=choices,
        minimum=minimum,
        maximum=maximum,
        max_length=max_length,
    )


def _text(spec: Mapping[str, Any], key: str, name: str, limit: int) -> str:
    value = spec.get(key, "")
    if not isinstance(value, str):
        raise PluginManifestError(f"Setting {name!r}: '{key}' must be text.")
    if len(value) > limit:
        raise PluginManifestError(
            f"Setting {name!r}: '{key}' has at most {limit} characters."
        )
    return value.strip()


def _number(
    spec: Mapping[str, Any], key: str, name: str, *, whole: bool, default: Any = None
) -> Any:
    if key not in spec:
        return default
    value = spec[key]
    allowed = (int,) if whole else (int, float)
    if isinstance(value, bool) or not isinstance(value, allowed):
        kind = "a whole number" if whole else "a number"
        raise PluginManifestError(f"Setting {name!r}: '{key}' must be {kind}.")
    return value


def _choices(data: Any, name: str) -> tuple[tuple[Any, str], ...]:
    if not isinstance(data, list) or not data:
        raise PluginManifestError(
            f"Setting {name!r}: 'choices' must be a list of choices."
        )
    if len(data) > MAX_CHOICES:
        raise PluginManifestError(
            f"Setting {name!r} has more than {MAX_CHOICES} choices."
        )
    found: list[tuple[Any, str]] = []
    for item in data:
        if not isinstance(item, Mapping) or set(item) - {"value", "label"}:
            raise PluginManifestError(
                f'Setting {name!r}: each choice is {{"value": …, "label": …}}.'
            )
        value = item.get("value")
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            raise PluginManifestError(
                f"Setting {name!r}: a choice's value is text or a whole number."
            )
        label = item.get("label", str(value))
        if not isinstance(label, str) or len(label) > MAX_LABEL_LENGTH:
            raise PluginManifestError(
                f"Setting {name!r}: a choice's label is short text."
            )
        if value in [existing for existing, _ in found]:
            raise PluginManifestError(
                f"Setting {name!r}: the choice {value!r} is there twice."
            )
        found.append((value, label))
    return tuple(found)


def css_name(plugin: str, setting: str) -> str:
    """The CSS custom property of a setting: ``--plugin-cookie-consent-background``."""
    return f"--plugin-{plugin.replace('_', '-')}-{setting.replace('_', '-')}"


def resolve_values(
    settings: tuple[PluginSetting, ...], stored: Mapping[str, Any] | None
) -> dict[str, Any]:
    """
    Return every setting's value: the stored one when it is set and valid,
    else the default. Stored values of settings the plugin no longer
    declares are left out.
    """
    stored = stored or {}
    values: dict[str, Any] = {}
    for setting in settings:
        value = stored.get(setting.name)
        if value is None or value == "":
            values[setting.name] = setting.default
            continue
        try:
            values[setting.name] = setting.clean(value)
        except ValueError:
            values[setting.name] = setting.default
    return values
