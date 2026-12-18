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
(the editor and data bindings still find them). A layout without a content
node raises `LayoutManagerError`; a page whose layout is missing is shown on
its own.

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
(superusers see all). Adding one creates it with an empty tree; **Edit with
MCMS** opens it in the editor, where the content node is set like any other
node value.

## Development

```bash
uv run pytest tests/layouts
```
