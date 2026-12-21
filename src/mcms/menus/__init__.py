"""
Menus: each site's lists of links, shown by ``menu`` elements.

A menu holds links to pages of its site or to any address, nested up to
three levels. A ``menu`` element (in a page or a layout) shows one by its
identifier; the renderer marks the current page, and links to pages the
visitor may not see, or pages not published, are left out.
"""

from mcms.menus.exceptions import MenuError
from mcms.menus.lookup import SiteMenus

__all__ = ["MenuError", "SiteMenus"]
