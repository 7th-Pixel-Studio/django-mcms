# Editing pages

This guide is for the people who write and arrange content. Everything
happens in the Django admin and the MCMS editor it opens.

## Who can edit

| Who | Can |
| --- | --- |
| Superusers | Everything, on every site |
| Editors | Pages and layouts of their sites; themes and files (shared by all sites) |
| Other staff | Nothing in MCMS |

An editor is a user who is **staff**, a member of the **MCMS Editors**
group, and listed as an editor in the **Site settings** of each site they
work on (admin: **MCMS Sites › Site settings**; superusers only). With
`SITE_ID` set and only one site, add them there once. Any editor can
publish.

## Pages, layouts and templates

- A **page** is what visitors see at a path (`/about/`). Its content is a
  tree of components.
- A **layout** is the frame around pages: header, navigation, footer. One
  of its elements is marked as the place for the page's content. Change the
  layout and every page using it changes.
- A **template** is a ready-made group of components (a hero, a pricing
  table) you add to a page and then edit. Adding one copies it; later
  changes to the template do not touch your page.
- A **shared section** is a part of a page you edit once and place on many
  pages: a newsletter sign-up, a call to action. Change it and every page
  showing it changes. See [Shared sections](#shared-sections).
- A **menu** is a list of links to pages and addresses, shown by a Menu
  element. See [Menus](#menus).

## The editor

Open a page from **MCMS Pages › Pages** (or a layout from **MCMS Layouts ›
Layouts**) with **Edit with MCMS**.

| Area | Use it to |
| --- | --- |
| Canvas (middle) | See the page; click an element to select it, double-click text to edit it in place |
| Breadcrumbs (above the canvas) | Select a parent of the selected element |
| Structure (left) | See the tree, drag elements to move them |
| Components (right) | Add an element inside the selected one; templates are listed at the end |
| Properties (right) | Change the selected element's data context, its fields (text, links, images, variant) and its own style |
| Status line | "All changes saved", or what went wrong |

Choosing a layout under **Select Layout** saves it at once, and the canvas
shows the page inside it; the layout's own elements are edited in the layout
editor, not here.

An element's own look is set under **Style** in its properties: **Properties**
for the element itself (`margin-top` = `var(--space-xl)`), **States** for how
it looks on hover or focus, and **Responsive** for larger screens. Each opens
with a click; **+ Add property**, **+ Add state** and **+ Add breakpoint** add
entries. Prefer the theme for anything that should look the same everywhere.

Below the style, **Effects** switches the theme's effects on for the element
(`lift`, `glow`…), and **Animation** chooses one of the theme's animations,
when it plays (scrolled into view, on load, or repeating), and optionally its
duration and delay. **Play** shows it again on the canvas. Both lists come
from the site's theme ([Themes](03-Themes.md#animations)).

**Access** says who sees the element and everything inside it: everyone,
guests only, signed-in visitors, staff, members of groups, or visitors
matching a condition. Elements with a rule are outlined on the canvas;
**Preview as** (above the canvas) shows the page as a guest, a signed-in
visitor, staff or a member of a group would see it. Who may see a whole
page is set in the page's settings in the admin. See
[Access and members](09-Access-and-members.md).

Changes are saved as a **draft** as you work. Visitors see the page only
after **Publish**; after publishing, keep editing the draft and publish
again when it is ready.

Undo and redo (Ctrl+Z, Ctrl+Shift+Z) go back through your changes; copy and
paste (Ctrl+C, Ctrl+V) work between pages and layouts. Press **?** for all
shortcuts.

If an element cannot be shown (for example, its data is missing), the
canvas shows a placeholder in its place: select it to fix or delete it.
Visitors never see placeholders.

## Page settings

In the admin, a page has:

| Field | Effect |
| --- | --- |
| Site | The website the page belongs to |
| Title | The browser tab and search results (`Title | Site name`) |
| Identifier, Slug | Stable names for the page, unique within its site (`about`) |
| Path | The address, starting and ending with `/`. Change it and the old address redirects to the new one |
| Description | The summary search engines show |
| Language | The page's language (`en`, `fr-CA`…); empty uses the project's `LANGUAGE_CODE` |
| Noindex | Asks search engines not to index the page, and leaves it out of the sitemap |

Text that must never be translated by browsers or online translators (a
brand name, an address) can be marked with the element's `no_translate`
property.

Redirects of your own (for example from an old site's addresses) are under
**MCMS Pages › Redirects**.

## Shared sections

Create one in **MCMS Shared sections › Shared sections › Add**: choose the
site, a name and an identifier such as `newsletter-signup` (lowercase words
joined by dashes; it cannot be changed later). Then **Edit with MCMS** opens
it in the editor, which works as for a page. Nothing shows on pages until
you **Publish** the section; after that, editing it changes its draft, and
pages change only when you publish again, all at once.

To place it, add a **Shared section** element (under *Structure*) to a page
or a layout and choose the section in its `section` field. On the canvas
the section shows with a dashed outline; its content cannot be changed
there. The element's buttons:

- **Edit shared section** opens the section's editor in a new tab. Publish
  it there, then reload the page editor to see the change.
- **Make it part of this page** replaces the element with a copy of the
  section, which you can then change on this page only. It no longer
  follows changes to the shared section.

A shared section shows the same everywhere: it cannot use the data of the
page it is placed on (a blog post's title, say), only the visitor's
(`--viewer.name--`) and the address's (`--url.…--`, `--query.…--`). It
cannot hold another shared section. Its text is found by site search on
the pages that place it.

A section that is placed somewhere cannot be deleted: the delete page lists
the pages and layouts using it. Remove it from those first (or make it part
of each page).

## Menus

Menus are lists of links, edited in **MCMS Menus › Menus**. **Add** one with
its site, a name and an identifier such as `main` or `footer-links`
(lowercase words joined by dashes; it cannot be changed later), save, and
the menu's page shows its links:

- **+ Add link**, then give it a **Label** and choose **Page** (a page of
  the site; leave the label empty to use the page's title) or **Address**
  (`/shop/`, `#contact`, `https://…`, `mailto:…`, `tel:…`). **New tab**
  opens it in a new tab.
- **+ Link inside** adds a link under it, which shows as a drop-down on wide
  screens. Menus have three levels at most.
- The arrows move a link up or down, out one level, or into the link above;
  **✕** removes it with the links inside it.

Save: every page showing the menu changes at once. Links to a page follow
it when it moves or is renamed; links to pages that are not published, or
that the visitor may not see, are not shown.

To show a menu, add a **Menu** element (under *Navigation*), usually in a
layout's header, and choose the menu in its `menu` field (**Edit menu**
opens it in the admin). `label` names it for screen readers ("Main menu",
"Footer"); `toggle_label` is the button phones show. The current page is
marked. On phones the links wait behind that button and open as a panel
over the page, without moving the header; choosing a link closes it. On
wide screens they form a row whose links open drop-downs. Where it switches, and its colours
and spacing, come from the theme (its `md` breakpoint and its tokens).

## Files

**MCMS Files › Files** is the library of images, documents, video and
audio. Upload several at once with **Upload files**, into a folder such as
`blog/2026`; the **folder** filter shows a folder's files, and **Move
selected** moves files to another folder. In the editor, image, video and
audio elements have a **Select image** (video, audio) button next to their
source that opens the same library, with the same folders, where you can
also upload.

Open an image in the library to give it:

- **Alt text**, which describes the image for people who cannot see it.
  Choosing the image in the editor fills it in for an image element that has
  none (you can change it there), and a page uses it for an image placed
  with empty alt text. Leave it empty for decorative images.
- A **focal point**: click the most important part of the image, such as a
  face. When a design crops the image to another shape (square cards, a
  wide banner), that part stays in view.

With Pillow installed (`django-mcms[images]`), MCMS also makes smaller
copies of each image when it is uploaded, and pages let each browser
download the smallest one that looks sharp on its screen. Nothing changes
in the editor; phones simply download less.

Allowed are common images, documents, video, audio and fonts, up to 20 MB
each. HTML, scripts and SVG are refused, because a browser would run them.

## Themes

A site's look comes from its theme. Editors can change themes in **MCMS
Design › Themes › Edit with MCMS**; themes are shared by all sites, so a
change shows on every site using that theme. See [Themes](03-Themes.md).
