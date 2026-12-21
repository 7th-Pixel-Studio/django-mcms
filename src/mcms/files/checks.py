"""
System checks of the file library (``manage.py check``).

* ``mcms_files.I001``: Pillow is not installed, so images are shown at their
  original size (no smaller copies, sizes or ``srcset``).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from django.apps import AppConfig
from django.core import checks

from mcms.files.images import pillow_available


@checks.register(checks.Tags.compatibility)
def check_pillow(
    app_configs: Sequence[AppConfig] | None = None, **kwargs: Any
) -> list[checks.CheckMessage]:
    """Suggest Pillow when it is missing."""
    if pillow_available():
        return []
    return [
        checks.Info(
            "Pillow is not installed: images are shown at their original size.",
            hint=(
                'Install django-mcms with images, pip install "django-mcms[images]", '
                "for smaller copies of each image (srcset), then run "
                "manage.py mcms_images rebuild."
            ),
            id="mcms_files.I001",
        )
    ]
