"""
Django system checks for django-mcms.

These checks validate the framework configuration before the application
starts, providing early feedback about invalid or deprecated settings.
"""

from django.core.checks import CheckMessage
from django.core.checks import Error
from django.core.checks import Tags
from django.core.checks import Warning
from django.core.checks import register
from django.core.exceptions import ImproperlyConfigured

from mcms_core.constants import CheckIDs
from mcms_core.constants import MCMS_PREFIX
from mcms_core.definitions import SETTING_DEFINITIONS
from mcms_core.definitions import SettingDefinition
from mcms_core.settings import mcms_settings


def _check_setting(
    name: str,
    definition: SettingDefinition,
) -> list[CheckMessage]:
    """
    Validate a single MCMS setting.

    Parameters
    ----------
    name:
        Name of the setting without the ``MCMS_`` prefix.

    definition:
        Metadata describing the setting.

    Returns
    -------
    list[CheckMessage]
        A list of Django check messages.
    """
    messages: list[CheckMessage] = []

    setting_name = f"{MCMS_PREFIX}_{name}"

    try:
        value = getattr(mcms_settings, name)
    except ImproperlyConfigured as exc:
        messages.append(
            Error(
                str(exc),
                id=CheckIDs.INVALID_SETTING,
            )
        )
        return messages

    # ------------------------------------------------------------------
    # Required setting validation
    # ------------------------------------------------------------------
    if definition.required and value in ("", None):
        messages.append(
            Error(
                f"{setting_name} must not be empty.",
                id=CheckIDs.REQUIRED_SETTING,
            )
        )

    # ------------------------------------------------------------------
    # Deprecation warning
    # ------------------------------------------------------------------
    if definition.deprecated:
        message = f"{setting_name} is deprecated"

        if definition.since:
            message += f" since version {definition.since}"

        if definition.removed_in:
            message += (
                f" and will be removed in version "
                f"{definition.removed_in}"
            )

        message += "."

        messages.append(
            Warning(
                message,
                id=CheckIDs.DEPRECATED_SETTING,
            )
        )

    return messages


@register(Tags.compatibility)
def check_settings(
    app_configs: list | None = None,
    **kwargs: object,
) -> list[CheckMessage]:
    """
    Validate all MCMS settings.

    This check iterates over every setting defined by the framework and
    validates its configured value.

    Parameters
    ----------
    app_configs:
        Django application configurations.

    **kwargs:
        Additional keyword arguments supplied by Django.

    Returns
    -------
    list[CheckMessage]
        Validation errors and warnings.
    """
    messages: list[CheckMessage] = []

    for name, definition in SETTING_DEFINITIONS.items():
        if not definition.check:
            continue

        messages.extend(
            _check_setting(
                name,
                definition,
            )
        )

    return messages


@register(Tags.compatibility)
def check_environment(
    app_configs: list | None = None,
    **kwargs: object,
) -> list[CheckMessage]:
    """
    Validate the runtime environment.

    Parameters
    ----------
    app_configs:
        Django application configurations.

    **kwargs:
        Additional keyword arguments supplied by Django.

    Returns
    -------
    list[CheckMessage]
        Environment-related issues.
    """
    return []


@register(Tags.compatibility)
def check_framework(
    app_configs: list | None = None,
    **kwargs: object,
) -> list[CheckMessage]:
    """
    Validate internal framework state.

    Future versions of this check will validate framework registries,
    plugin compatibility, and other runtime configuration.

    Parameters
    ----------
    app_configs:
        Django application configurations.

    **kwargs:
        Additional keyword arguments supplied by Django.

    Returns
    -------
    list[CheckMessage]
        Framework-related issues.
    """
    return []