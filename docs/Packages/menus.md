# mcms.menus

Menus: each site's lists of links, edited in the admin and shown by `menu`
elements in pages and layouts, with the current page marked. Why it works
this way: [ADR-020](../Architecture/Architecture-Decision-Records/ADR-020-Menus.md).

## The menu

| | |
| --- | --- |
| `MenuModel` | Table `mcms_menus_menu`: `site`, `identifier` (unique per site, lowercase words joined by dashes, fixed once created), `name`, `items` (the links) |
| `mcms.menus.items` | `clean_items(data, page_ids=None)` checks and tidies links (raises `MenuError`); `check_url(url)`; `page_ids_in(items)` |
| `SiteMenus(site_id)` | A site's menus as links ready to show (`menu(identifier)`; each read once per instance) |
| `MenuError` | Links that are not valid; the message names the link |

Each link is stored as:

```json
{"label": "Services", "page": "<page id>", "url": "", "new_tab": false, "children": []}
```

A link leads to a **page** of the menu's site (`page`; an empty label takes
the page's title) or to an **address** (`url`): a path of the site
(`/shop/`), `#part`, or an `https://`, `http://`, `mailto:` or `tel:`
address. `children` are the links inside it, down to the **third level**. A
menu has at most 200 links; labels at most 100 characters.

When shown, a page link takes the page's current path and title, so moving
or renaming a page never breaks a menu. Links to pages that are gone, not
published, or whose path has parameters are left out (with the links inside
them), and links to pages the visitor may not see (their access rule) are
left out for that visitor.

Menus have no drafts: saving a menu changes the site at once.

## Showing a menu

The built-in component `menu` (category *navigation*, a `nav`) has the
fields `menu` (the identifier), `label` (its name for screen readers,
`aria-label`; default *Main menu*) and `toggle_label` (the narrow-screen
button; default *Menu*). The HTML is described in
[Pages and scripts](../API/frontend.md#menus). The current page's link gets
`aria-current="page"` and the links around it `menu__item--current-parent`.

| Case | Visitors | Editor canvas | Event |
| --- | --- | --- | --- |
| No identifier, or a menu the site does not have | Nothing | A note in the element | `render.menu_missing` |

The runtime passes the page's site's menus to every page it renders
(`MCMSRuntime.menus_for(site_id)`).

## Layout on every screen

Every theme's CSS has the menu rules (`mcms.design.menu`), before the
theme's own styles:

- **Narrow screens**: the links in a column. With the bundled `mcms_menu`
  plugin, they wait behind the **Menu** button and open as a panel over the
  page, just below the button (it follows the button when the page
  scrolls), so the header and the content do not move; a long menu scrolls
  inside the panel. Each link with links inside has a button that opens
  them.
- **Wide screens**, from the theme's `md` breakpoint (or its first, if it
  has no `md`): a row; links inside open as a drop-down on hover, on
  keyboard focus, or with their button; the third level shows indented in
  the drop-down.
- Choosing a link follows it and closes the menu (also for `#part` links
  on the same page, and when coming back with the browser's Back button).
- Escape closes what is open and returns the focus to its button; a click
  outside closes the menu.
- Without JavaScript every link is shown on narrow screens, and drop-downs
  open on hover and keyboard focus.

Colours, spacing, corners and shadows come from the theme's tokens
(`color.text`, `color.accent`, `color.surface`, `color.surface-alt`,
`color.border`, `color.focus`, `space.*`, `radius.*`, `shadow.md` or
`shadow.lg`, `size.control-height`). A theme style named `menu` styles the
`<nav>` itself.

## Admin and editor

**MCMS Menus › Menus** lists a site's menus. A new menu takes its site, name
and identifier; its page then has the links editor: a nested list where
each link has a label, **Page** (a page of the site) or **Address**, **New
tab**, and buttons to move it up or down, out one level or into the link
above, remove it, or add a link inside. **Show JSON** shows the stored form,
which can be edited directly when JavaScript is off. Saving checks every
link. Editors see the menus of their sites; the "MCMS Editors" group gets
the permissions.

In the page and layout editors, the Menu element's `menu` field offers the
site's menus, and **Edit menu** opens the chosen one in the admin.

## Dependencies

`mcms.core`, `mcms.render` (`MenuLink`), `mcms.sites`, and `mcms.pages` (a
page link's path, title, publication and access).

## Development

```bash
uv run pytest tests/menus tests/render/renderer/test_renderer_menus.py
```
