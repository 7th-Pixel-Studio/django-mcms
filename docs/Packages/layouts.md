# mcms.layouts

A layout is a shared frame (header, navigation, footer) that pages are shown
inside. Each layout belongs to a site; its identifier is unique within the
site. A page names its layout (`Page.layout`); the editor's **Select layout**
sets it.

## The content node

One node of the layout marks where a page's content goes: a `primary` or
`empty` node whose `layout-content` value is true. `MCMSLayout.content_node`
returns its id (or `None`).

When a page is shown, `LayoutManager.join_layout_to_content(layout, tree)`
returns a new tree: a copy of the layout with the page's tree inside the
content node. Neither tree is changed, and the page's nodes keep their ids
(the editor and data bindings still find them).

A layout must have a content node:

- a new layout (admin, `create_new()` without a tree) starts with one: an
  `empty` node marked `layout-content`, shown as **Page content** in the
  editor's Structure;
- `LayoutManager.create_new()` and `update()` raise
  `LayoutContentMissingError` (a `LayoutManagerError`) for a tree without one,
  and the layout editor refuses an operation that would remove it (deleting
  it, unticking `layout-content`);
- the template **Layout Data Content** adds one; it is offered only in the
  layout editor.

A page is never stopped by its layout: if the layout is missing, has no
content node (one stored before this check), or the page fails to render
inside it, the page is rendered on its own and `render.layout_unusable` is
logged.

## Storing layouts

| | |
| --- | --- |
| Model | `LayoutModel` (`site`, `identifier`, `name`, `render_tree` as JSON) |
| Repository | `LayoutRepository`: `create`, `get(identifier, site_id)`, `get_by_id`, `get_all(site_id)`, `update`, `delete` |
| Manager | `apps.get_app_config("mcms_layouts").layout_manager`: `create_new`, `update`, `delete`, `join_layout_to_content` |

Methods that look a layout up by identifier take a `site_id`; without one,
`settings.SITE_ID` is used. The database is the source of truth; the manager's
`LayoutRegistry` only remembers layouts read so far.

## Admin

**MCMS Layouts › Layouts** lists the layouts of the sites an editor may edit
(superusers see all). Adding one creates it with a tree holding only the
content node; **Edit with MCMS** opens it in the editor, where headers and
footers are added around **Page content**. The layout editor has no **Select Layout** and no **Publish**:
layouts have no drafts, so each change is live once saved.

In the page editor, **Select Layout** saves the choice at once, and the canvas
shows the page inside the layout, as visitors see it. The layout's own
elements are not selectable there (they are edited in the layout editor). A
layout that no longer exists, or has no content node, is reported as an
`editor.layout_unusable` warning and the page is shown alone.

## Development

```bash
uv run pytest tests/layouts
```
