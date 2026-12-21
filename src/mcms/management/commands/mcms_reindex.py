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
        from mcms.sections.lookup import SiteSections

        count = 0
        # The text of shared sections is part of the pages that place them.
        sections: dict[int, SiteSections] = {}
        for version in PageVersionModel.objects.filter(
            status=PageStatus.PUBLISHED.value
        ).select_related("page"):
            site_id = version.page.site_id
            if site_id not in sections:
                sections[site_id] = SiteSections(site_id)
            version.search_text = _search_text(
                version.render_tree, sections=sections[site_id]
            )
            version.save(update_fields=["search_text"])
            count += 1
        self.stdout.write(self.style.SUCCESS(f"Reindexed {count} published page(s)."))
