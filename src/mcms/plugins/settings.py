"""
Settings of the plugin system.

Read from Django's settings each time, so ``override_settings`` works in tests.

``MCMS_PLUGINS_ROOT``
    Folder where installed plugins are kept (outside the code, writable by the
    web server, and the same for every process). Unset, plugins cannot be
    installed; the plugins that ship with MCMS still work.
``MCMS_PLUGINS_MAX_UPLOAD_SIZE``
    Largest plugin ZIP accepted from the admin, in bytes (default 20 MiB).
``MCMS_PLUGIN_STORE_URL``
    The store's ``index.json`` (HTTPS). ``None`` turns the store off.
``MCMS_PLUGIN_STORE_TIMEOUT``
    Seconds to wait for the store (default 10; downloads may take 6 times as
    long).
``MCMS_PLUGIN_STORE_CACHE``
    Seconds to keep the store index (default 3600).
"""

from __future__ import annotations

from pathlib import Path

from django.conf import settings

#: Default ``MCMS_PLUGINS_MAX_UPLOAD_SIZE``: 20 MiB.
DEFAULT_MAX_UPLOAD_SIZE: int = 20 * 1024 * 1024

#: Plugins that ship with MCMS (read-only; never written to).
BUNDLED_ROOT: Path = Path(__file__).resolve().parent / "bundled"


def plugins_root() -> Path | None:
    """Return ``MCMS_PLUGINS_ROOT`` as an absolute path, or ``None`` if unset."""
    value = getattr(settings, "MCMS_PLUGINS_ROOT", None)
    if not value:
        return None
    return Path(value).expanduser().resolve()


def max_upload_size() -> int:
    """Return ``MCMS_PLUGINS_MAX_UPLOAD_SIZE`` in bytes."""
    return int(
        getattr(settings, "MCMS_PLUGINS_MAX_UPLOAD_SIZE", DEFAULT_MAX_UPLOAD_SIZE)
    )


#: Default ``MCMS_PLUGIN_STORE_URL``.
DEFAULT_STORE_URL: str = "https://raw.githubusercontent.com/7th-Pixel-Studio/mcms-plugin-store/main/index.json"


def store_url() -> str | None:
    """Return ``MCMS_PLUGIN_STORE_URL`` (``None`` turns the store off)."""
    value = getattr(settings, "MCMS_PLUGIN_STORE_URL", DEFAULT_STORE_URL)
    return str(value) if value else None


def store_timeout() -> float:
    """Return ``MCMS_PLUGIN_STORE_TIMEOUT`` in seconds."""
    return float(getattr(settings, "MCMS_PLUGIN_STORE_TIMEOUT", 10.0))


def store_cache_seconds() -> int:
    """Return ``MCMS_PLUGIN_STORE_CACHE`` in seconds."""
    return int(getattr(settings, "MCMS_PLUGIN_STORE_CACHE", 3600))
