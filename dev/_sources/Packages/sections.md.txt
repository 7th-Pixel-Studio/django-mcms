# mcms.sections

Shared sections: parts of a page edited once and placed on many pages and
layouts of a site, such as a newsletter sign-up or a call to action. Why it
works this way: [ADR-019](../Architecture/Architecture-Decision-Records/ADR-019-Shared-Sections.md).

## The section

| | |
| --- | --- |
| `SharedSectionModel` | Table `mcms_sections_shared_section`: `site`, `identifier` (unique per site, lowercase words joined by dashes, fixed once created), `name`, `draft_tree`, `published_tree` (empty until published), `published_at` |
| `SharedSection` | The section as a dataclass: `id`, `site_id`, `identifier`, `name`, `draft_tree`, `published_tree`, `published_at` |
| `SectionRepository` | `create(site_id=, identifier=, name=, tree=None)`, `get_by_id`, `get(site_id, identifier)`, `all(site_id)`, `published_tree(site_id, identifier)`, `save_draft(section)`, `publish(section_id)`, `has_unpublished_changes(section)` |
| `SiteSections(site_id)` | The site's published sections for the renderer and search (`section_tree(identifier)`; each read once per instance) |
| `section_usages(site_id, identifier)` | The pages (draft or published version) and layouts that place a section, as `Usage(kind, id, label)` |
| `SectionError`, `SectionNotFoundError` | A taken identifier; a section that does not exist |

A new section is an empty container and unpublished: pages placing it show
nothing until it is published. `publish` makes the draft what pages show and
rebuilds the search text of the published pages placing it.

## Placing a section

The built-in component `shared_section` (category *structure*, a `div`) has
one field, `section`: the identifier. The renderer
([mcms.render](render.md)) shows the section's published tree inside it,
with the data every element starts with (`--url.…--`, `--query.…--`,
`--viewer.…--`), never the page's data contexts. Access rules inside the
section apply as anywhere. What visitors get when something is wrong:

| Case | Visitors | Editor canvas | Event |
| --- | --- | --- | --- |
| No identifier, unknown, or not published | Nothing | A note in the element | `render.section_missing` |
| A section inside a section | Nothing | A note | `render.section_nested` |

The runtime passes the page's site's sections to every page it renders
(`MCMSRuntime.sections_for(site_id)`); a layout placing a section shows it on
every page using the layout.

## Admin and editor

**MCMS Shared sections › Shared sections** lists a site's sections with
their state (*Not published*, *Published*, *Published, with unpublished
changes*), where they are used, and **Edit with MCMS**. Editors see the
sections of their sites; the "MCMS Editors" group gets the section
permissions. A section that is used cannot be deleted: the delete page
lists the pages and layouts placing it instead of a delete button.

The section editor is the page editor on the section's draft, with
**Publish** and no layout. It does not offer the Shared section element, and
refuses any change that would put one in the section. In the page and
layout editors, the Shared section element's `section` field offers the
site's sections, and two buttons:

- **Edit shared section** opens the section's editor in a new tab;
- **Make it part of this page** replaces the element with a copy of the
  published section (operation `detach_section`), which then belongs to the
  page.

Clicking the section's content on the canvas selects the element placing it.

## Dependencies

`mcms.core`, `mcms.components`, `mcms.render`, `mcms.sites`, `mcms.layouts`
and `mcms.pages` (their trees, to find usages; the pages' search text).

## Development

```bash
uv run pytest tests/sections tests/render/renderer/test_renderer_shared_sections.py
```
