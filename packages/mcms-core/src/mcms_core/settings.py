"""
Settings wrapper for django-mcms.

The wrapper provides a typed interface over Django's settings object,
falling back to sensible defaults where necessary.
"""

from __future__ import annotations

from typing import Any

from django.conf import settings as django_settings

from mcms_core.constants import MCMS_PREFIX

from mcms_core.definitions import SETTING_DEFINITIONS

class MCMSSettings:
    """
    Provides access to django-mcms settings.

    Settings are resolved dynamically from Django's global settings,
    allowing Django's ``override_settings()`` utility to work correctly
    during tests.
    """

    def __getattr__(self, name: str) -> Any:
        """
        Retrieve a setting.

        Parameters
        ----------
        name:
            Name of the setting without the ``MCMS_`` prefix.

        Returns
        -------
        Any
            The configured value or its default.
        """
        setting_name = f"{MCMS_PREFIX}_{name}"

        definition = SETTING_DEFINITIONS.get(name)

        # Identify unknown settings and raise an exception to prevent typos.
        if definition is None:
            raise AttributeError(
                f"Unknown MCMS setting '{name}'."
            )

        validator = definition.validator
        value = getattr(
            django_settings,
            setting_name,
            definition.default,
        )

        if validator is not None:
            value = validator(setting_name, value)

        return value
    
mcms_settings = MCMSSettings()