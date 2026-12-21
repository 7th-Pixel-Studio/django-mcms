# ADR-020: Menus

**Status:** Accepted (21 December 2026)

## Context

Every site needs navigation: a main menu, footer links. Built by hand from
links and lists, it breaks when a page moves, cannot mark the current page,
and does not adapt to phones. Editors need to change a menu once, for every
page; visitors need a menu that works with a keyboard, a screen reader, a
phone, and without JavaScript.

## Decision

1. **A menu** is a list of links stored once per site (`mcms.menus`,
   `MenuModel`), named by an identifier unique within the site that never
   changes. It is edited in the admin and saved live, without drafts.
2. **Links** lead to a page of the site, stored by its id, or to an address
   (a site path, `#part`, `https://`, `http://`, `mailto:`, `tel:`; nothing
   that can run script). Links hold links, **three levels** deep at most.
3. **Page links follow their page**: shown with its current path and title
   (unless the link has a label of its own). Links to pages that are not
   published or are gone are left out; links to pages the visitor may not
   see are left out for that visitor (the page's access rule, ADR-018).
4. **Showing**: the built-in component `menu` names a menu; the renderer
   receives the site's menus through `MenuLookup`
   (`Renderer.render(menus=…)`) and writes a `nav` with nested lists, the
   current page marked with `aria-current="page"`.
5. **Responsive by the theme**: every theme's CSS has the menu rules, built
   from the theme's tokens and its `md` breakpoint (or its first): a column
   on narrow screens, a row with drop-downs on wide ones. The bundled
   plugin `mcms_menu` adds the menu button and the sub-menu buttons
   (`aria-expanded`, Escape); without it every link is reachable (all shown
   on narrow screens, drop-downs on hover and focus on wide ones).
6. **Layer**: `mcms.menus` is a Features package after `pages` (it reads
   page paths, titles, publication and access).

## Consequences

- Moving or renaming a page updates every menu at once; deleting it removes
  its link (and the links inside it) from menus.
- Menus are not searched: their text is navigation, not content.
- A theme changes the look of menus through its tokens; the breakpoint is a
  theme breakpoint, so menus switch where the theme's layouts do.

## Alternatives considered

- **Menus as page content** (links in a navigation element): no current
  page, no single place to change, links break when pages move.
- **Menus built from the page tree**: a site's structure is rarely its
  navigation; editors could not add addresses or reorder freely.
- **Drafts for menus**: menus are small and their changes easy to check;
  live saving keeps them simple. Drafts can be added later.
