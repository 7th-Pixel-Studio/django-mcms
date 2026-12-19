"""
System checks of the plugin settings (``manage.py check``).

* ``mcms_plugins.I001``: ``MCMS_PLUGINS_ROOT`` is not set, so plugins cannot
  be installed (the bundled ones still work).
* ``mcms_plugins.E001``: ``MCMS_PLUGINS_ROOT`` is inside the MCMS code.
* ``mcms_plugins.W001``: ``MCMS_PLUGINS_ROOT`` exists but cannot be written.
"""

from __future__ import annotations

import os
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from django.apps import AppConfig
from django.core import checks

import mcms
from mcms.plugins.settings import plugins_root


@checks.register(checks.Tags.compatibility)
def check_plugins_root(
    app_configs: Sequence[AppConfig] | None = None, **kwargs: Any
) -> list[checks.CheckMessage]:
    """Check ``MCMS_PLUGINS_ROOT``."""
    root = plugins_root()
    if root is None:
        return [
            checks.Info(
                "MCMS_PLUGINS_ROOT is not set: plugins cannot be installed.",
                hint=(
                    "Set it to a folder outside your code that the web server "
                    "can write to, e.g. BASE_DIR / 'plugins'."
                ),
                id="mcms_plugins.I001",
            )
        ]
    code = Path(mcms.__file__).resolve().parent
    if root == code or root.is_relative_to(code):
        return [
            checks.Error(
                "MCMS_PLUGINS_ROOT is inside the MCMS code.",
                hint="Use a folder of your project or server, outside site-packages.",
                id="mcms_plugins.E001",
            )
        ]
    if root.exists() and not os.access(root, os.W_OK | os.X_OK):
        return [
            checks.Warning(
                f"MCMS_PLUGINS_ROOT ({root}) cannot be written.",
                hint="Give the web server write access, or plugins cannot be installed.",
                id="mcms_plugins.W001",
            )
        ]
    return []
