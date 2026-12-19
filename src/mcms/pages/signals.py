"""Keep redirects in step when a page's path changes."""

from __future__ import annotations

from typing import Any

from mcms.pages.models.pages import PageModel
from mcms.pages.routing import record_path_change

_OLD_PATH = "_mcms_old_path"


def remember_old_path(
    sender: type[PageModel], instance: PageModel, **kwargs: Any
) -> None:
    """Before saving, note the page's stored path (pre_save)."""
    if instance.pk is None or kwargs.get("raw"):
        return
    old = (
        PageModel.objects.filter(pk=instance.pk).values_list("path", flat=True).first()
    )
    setattr(instance, _OLD_PATH, old)


def redirect_old_path(
    sender: type[PageModel], instance: PageModel, created: bool, **kwargs: Any
) -> None:
    """After saving, redirect the old path to the new one (post_save)."""
    old = getattr(instance, _OLD_PATH, None)
    if created or old is None or old == instance.path or kwargs.get("raw"):
        return
    record_path_change(instance.site_id, old, instance.path)
