# ADR-019: Shared Sections

**Status:** Accepted (21 December 2026)

## Context

Sites repeat parts of their pages: a newsletter sign-up, a call to action, a
contact block. Templates (ADR-012) are copied when they are added, so a
later change has to be made on every page by hand. Layouts frame every page
the same way, but a repeated part often belongs to some pages only, at
different places. Editors need a part they change once, everywhere it is
used, and that they can check before every page changes.

## Decision

1. **A shared section** is a tree of components stored once per site
   (`mcms.sections`, `SharedSectionModel`), named by an identifier that is
   unique within the site and never changes. It has a **draft**, which its
   editor changes, and a **published** version, which pages show; a new
   section is unpublished.
2. **Placing one**: the built-in component `shared_section` (field
   `section`, the identifier) goes in a page or a layout. The renderer shows
   the section's published tree inside it. Pages do not hold a copy: publishing
   the section changes every page at once.
3. **Its own data only**: a section is rendered with the data every element
   starts with (URL and query parameters, the viewer), never the data
   contexts of the page around it, so it looks the same wherever it is
   placed and can be previewed alone. Access rules inside it apply as
   anywhere.
4. **No nesting**: a section cannot hold another shared section. The section
   editor refuses it; the renderer leaves out one it finds
   (`render.section_nested`).
5. **Making it part of a page**: the editor operation `detach_section`
   replaces the element with a copy (new ids) of the published section,
   which then changes on its own.
6. **In use means not deletable**: the pages (draft or published) and
   layouts of the site that place a section are its *usages*; while it has
   any, the admin refuses to delete it and lists them.
7. **Search**: a page's search text includes the text of the published
   sections it places; publishing a section rebuilds the search text of the
   published pages that place it.
8. **Layer**: `mcms.sections` is a Features package after `pages` and
   `layouts` (it reads both, to find usages). The renderer receives the
   site's sections through `SectionLookup` (`Renderer.render(sections=…)`)
   and knows nothing of how they are stored; search receives the same
   lookup.

## Consequences

- One change, one publish, every page: the risk of a mistake reaching many
  pages at once is why sections have drafts.
- Two sections with the same content on one page produce the same element
  ids twice; this is harmless for styles and scripts that use classes.
- Finding usages reads the trees of the site's pages and layouts. That is
  fine for sites of thousands of pages; a stored index can be added later
  without changing the behaviour.
- A section placed in a layout shows on every page using the layout, like
  the rest of the layout.

## Alternatives considered

- **Saving changes live, without drafts**: simpler, but every save would
  reach every page at once.
- **Copies kept in step** (templates that update pages): every page would
  hold a copy to rewrite on each change, and pages edited by hand would
  conflict.
- **Sections that read the page's data**: more flexible, but a section
  would break on pages without that data and could not be previewed alone.
