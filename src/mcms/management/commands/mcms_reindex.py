"""``manage.py mcms_reindex``: rebuild the search text of published pages."""

from __future__ import annotations

from typing import Any

from django.core.management.base import BaseCommand


class Command(BaseCommand):
    """Store the search text of every published version again."""

    help = (
        "Rebuild site search text for published pages (after installing or "
        "changing components, or upgrading from a version without search)."
    )

    def handle(self, *args: Any, **options: Any) -> None:
        """Recompute and save the search text of each published version."""
        from mcms.pages.enums import PageStatus
        from mcms.pages.models.pages import PageVersionModel
        from mcms.pages.repository import _search_text

        count = 0
        for version in PageVersionModel.objects.filter(
            status=PageStatus.PUBLISHED.value
        ):
            version.search_text = _search_text(version.render_tree)
            version.save(update_fields=["search_text"])
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Reindexed {count} published page(s)."))
