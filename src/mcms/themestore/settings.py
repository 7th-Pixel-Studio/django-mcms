"""
Settings of the theme store.

Read from Django's settings each time, so ``override_settings`` works in tests.

``MCMS_THEME_STORE_URL``
    The store's ``index.json`` (HTTPS). ``None`` turns the store off.
``MCMS_THEME_STORE_PREVIEWS_URL``
    Where the store publishes previews and screenshots:
    ``<url>/<theme>/<version>/`` (HTTPS). ``None`` hides them.
``MCMS_THEME_STORE_TIMEOUT``
    Seconds to wait for the store (default 10; downloads may take 6 times as
    long).
``MCMS_THEME_STORE_CACHE``
    Seconds to keep the store index (default 3600).
"""

from __future__ import annotations

from django.conf import settings

#: Default ``MCMS_THEME_STORE_URL``.
DEFAULT_STORE_URL: str = "https://raw.githubusercontent.com/7th-Pixel-Studio/mcms-theme-store/main/index.json"

#: Default ``MCMS_THEME_STORE_PREVIEWS_URL`` (the store's GitHub Pages).
DEFAULT_PREVIEWS_URL: str = (
    "https://7th-pixel-studio.github.io/mcms-theme-store/previews"
)


def store_url() -> str | None:
    """Return ``MCMS_THEME_STORE_URL`` (``None`` turns the store off)."""
    value = getattr(settings, "MCMS_THEME_STORE_URL", DEFAULT_STORE_URL)
    return str(value) if value else None


def previews_url() -> str | None:
    """Return ``MCMS_THEME_STORE_PREVIEWS_URL`` without a trailing ``/``."""
    value = getattr(settings, "MCMS_THEME_STORE_PREVIEWS_URL", DEFAULT_PREVIEWS_URL)
    return str(value).rstrip("/") if value else None


def store_timeout() -> float:
    """Return ``MCMS_THEME_STORE_TIMEOUT`` in seconds."""
    return float(getattr(settings, "MCMS_THEME_STORE_TIMEOUT", 10.0))


def store_cache_seconds() -> int:
    """Return ``MCMS_THEME_STORE_CACHE`` in seconds."""
    return int(getattr(settings, "MCMS_THEME_STORE_CACHE", 3600))
