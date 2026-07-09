"""
Validation utilities for django-mcms settings.
"""

from __future__ import annotations

from typing import Any

from django.core.exceptions import ImproperlyConfigured


def validate_bool(name: str, value: Any) -> bool:
    """
    Validate that a setting is a boolean.

    Parameters
    ----------
    name:
        Setting name.

    value:
        Value to validate.

    Returns
    -------
    bool
        The validated value.

    Raises
    ------
    ImproperlyConfigured
        If the value is not a boolean.
    """
    if not isinstance(value, bool):
        raise ImproperlyConfigured(
            f"{name} must be a boolean."
        )

    return value


def validate_int(
    name: str,
    value: Any,
    *,
    minimum: int | None = None,
    maximum: int | None = None,
) -> int:
    """
    Validate an integer setting.
    """
    if not isinstance(value, int):
        raise ImproperlyConfigured(
            f"{name} must be an integer."
        )

    if minimum is not None and value < minimum:
        raise ImproperlyConfigured(
            f"{name} must be at least {minimum}."
        )

    if maximum is not None and value > maximum:
        raise ImproperlyConfigured(
            f"{name} must be at most {maximum}."
        )

    return value


def validate_str(name: str, value: Any) -> str:
    """
    Validate a string setting.
    """
    if not isinstance(value, str):
        raise ImproperlyConfigured(
            f"{name} must be a string."
        )

    return value