"""Where the renderer finds a site's menus."""

from __future__ import annotations

from typing import Any

from mcms.core.access import OPEN, PageAccess
from mcms.render.menus import MenuLink


class SiteMenus:
    """
    The menus of one site, as links ready to show
    (:class:`~mcms.render.protocols.MenuLookup`).

    A page link takes the page's path, its title when the link has no
    label, and its access rule. Links to pages that are gone, not published,
    or whose path has parameters are left out (with their links inside).
    Each menu is read once per instance; create one per render.
    """

    def __init__(self, site_id: int) -> None:
        """The menus of ``site_id``."""
        self.site_id = site_id
        self._menus: dict[str, tuple[MenuLink, ...] | None] = {}

    def menu(self, identifier: str, /) -> tuple[MenuLink, ...] | None:
        """Return the links of the menu ``identifier``; ``None`` if there is none."""
        if identifier not in self._menus:
            self._menus[identifier] = self._read(identifier)
        return self._menus[identifier]

    def _read(self, identifier: str) -> tuple[MenuLink, ...] | None:
        from mcms.menus.items import page_ids_in
        from mcms.menus.models.menu import MenuModel
        from mcms.pages.enums import PageStatus
        from mcms.pages.models.pages import PageModel

        items = (
            MenuModel.objects.filter(site_id=self.site_id, identifier=identifier)
            .values_list("items", flat=True)
            .first()
        )
        if items is None:
            return None
        stored: list[dict[str, Any]] = items if isinstance(items, list) else []
        pages = {
            str(page.pk): page
            for page in PageModel.objects.filter(
                site_id=self.site_id,
                pk__in=page_ids_in(stored),
                versions__status=PageStatus.PUBLISHED.value,
            ).distinct()
            if "<" not in page.path
        }
        return _links(stored, pages)


def _links(items: list[dict[str, Any]], pages: dict[str, Any]) -> tuple[MenuLink, ...]:
    links: list[MenuLink] = []
    for item in items:
        page_id = str(item.get("page") or "")
        children = _links(item.get("children") or [], pages)
        if page_id:
            page = pages.get(page_id)
            if page is None:
                continue
            rule = PageAccess.read(page.access).rule
            links.append(
                MenuLink(
                    label=str(item.get("label") or "") or page.title,
                    url=page.path,
                    new_tab=bool(item.get("new_tab")),
                    children=children,
                    rule=None if rule == OPEN else rule,
                )
            )
        elif item.get("url"):
            links.append(
                MenuLink(
                    label=str(item.get("label") or ""),
                    url=str(item["url"]),
                    new_tab=bool(item.get("new_tab")),
                    children=children,
                )
            )
    return tuple(links)
