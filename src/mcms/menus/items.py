"""
A menu's links, as stored (``MenuModel.items``) and checked.

Each link is an object::

    {"label": "Services", "page": "<page id>", "url": "", "new_tab": false,
     "children": [ … ]}

A link leads to a page of the menu's site (``page``; its label may be empty,
the page's title is then used) or to an address (``url``: a site path such as
``/shop/``, ``#contact``, or an ``https://``, ``http://``, ``mailto:`` or
``tel:`` address). ``children`` are the links inside it; menus have at most
three levels.
"""

from __future__ import annotations

from collections.abc import Collection
from typing import Any, Final

from mcms.menus.exceptions import MenuError

#: Deepest level of links (the top level is 1).
MAX_DEPTH: Final[int] = 3

#: Most links in one menu, all levels together.
MAX_LINKS: Final[int] = 200

#: Longest label.
MAX_LABEL_LENGTH: Final[int] = 100

#: Longest address.
MAX_URL_LENGTH: Final[int] = 2000

#: Address beginnings that are allowed (a site path starts with ``/``).
ALLOWED_SCHEMES: Final[tuple[str, ...]] = ("https://", "http://", "mailto:", "tel:")


def check_url(url: str) -> str:
    """Return the address, tidied; raise :class:`MenuError` if it is not allowed."""
    url = url.strip()
    if not url:
        raise MenuError("A link needs a page or an address.")
    if len(url) > MAX_URL_LENGTH:
        raise MenuError(f"An address has at most {MAX_URL_LENGTH} characters.")
    if any(character.isspace() for character in url):
        raise MenuError(f"The address {url!r} has spaces.")
    if url.startswith("//"):
        raise MenuError(f"The address {url!r} must start with https:// or a single /.")
    if url.startswith(("/", "#")) or url.lower().startswith(ALLOWED_SCHEMES):
        return url
    raise MenuError(
        f"The address {url!r} is not allowed: use a path of the site (/shop/), "
        "#part, https://…, http://…, mailto:… or tel:…."
    )


def clean_items(
    data: Any, *, page_ids: Collection[str] | None = None
) -> list[dict[str, Any]]:
    """
    Return a menu's links in their stored form, checked and tidied.

    ``page_ids`` are the ids of the pages a link may lead to (the menu's
    site's); ``None`` skips that check.

    Raises
    ------
    MenuError
        If the links are not valid; the message names the link.
    """
    if data in (None, ""):
        return []
    if not isinstance(data, list):
        raise MenuError("A menu's links must be a list.")
    count = [0]
    return _clean(data, depth=1, page_ids=page_ids, count=count)


def _clean(
    items: list[Any],
    *,
    depth: int,
    page_ids: Collection[str] | None,
    count: list[int],
) -> list[dict[str, Any]]:
    cleaned: list[dict[str, Any]] = []
    for position, item in enumerate(items, start=1):
        where = f"Link {position} on level {depth}"
        if not isinstance(item, dict):
            raise MenuError(f"{where} is not an object.")
        count[0] += 1
        if count[0] > MAX_LINKS:
            raise MenuError(f"A menu has at most {MAX_LINKS} links.")
        label = str(item.get("label") or "").strip()
        if len(label) > MAX_LABEL_LENGTH:
            raise MenuError(
                f"{where}: a label has at most {MAX_LABEL_LENGTH} characters."
            )
        page = str(item.get("page") or "").strip()
        url = str(item.get("url") or "").strip()
        if page:
            if page_ids is not None and page not in page_ids:
                raise MenuError(f"{where} leads to a page that is not on this site.")
            url = ""
        else:
            try:
                url = check_url(url)
            except MenuError as error:
                raise MenuError(f"{where} ({label or 'no label'}): {error}") from error
            if not label:
                raise MenuError(
                    f"{where} needs a label (only page links take the page's title)."
                )
        children = item.get("children") or []
        if not isinstance(children, list):
            raise MenuError(f"{where}: its links must be a list.")
        if children and depth >= MAX_DEPTH:
            raise MenuError(
                f"Menus have at most {MAX_DEPTH} levels: {where} has links inside it."
            )
        cleaned.append(
            {
                "label": label,
                "page": page or None,
                "url": url,
                "new_tab": bool(item.get("new_tab")),
                "children": _clean(
                    children, depth=depth + 1, page_ids=page_ids, count=count
                ),
            }
        )
    return cleaned


def page_ids_in(items: list[dict[str, Any]]) -> set[str]:
    """Return the ids of the pages the links lead to, on every level."""
    found: set[str] = set()
    for item in items:
        if item.get("page"):
            found.add(str(item["page"]))
        found |= page_ids_in(item.get("children") or [])
    return found
