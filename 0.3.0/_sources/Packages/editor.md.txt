# mcms.editor

The page, layout and theme editors, and the endpoints their JavaScript calls.

## Pages

| URL (under the editor prefix) | View | Who |
| --- | --- | --- |
| `pages/<id>/edit/` | `PageEditorView` | Editors of the page's site |
| `layouts/<id>/edit/` | `LayoutEditorView` | Editors of the layout's site |
| `sections/<id>/edit/` | `SectionEditorView` | Editors of the section's site |
| `themes/<id>/edit/` | `ThemeEditorView` | Editors |

The canvas is rendered in `RenderMode.EDITOR`: a component that fails shows a
placeholder that can be selected and fixed or removed. Unknown ids are 404.

## Endpoints

| URL | Function | Body |
| --- | --- | --- |
| `tree/<page id>/` | `perform_tree_operation` | `{"operation": …, "layout"?: …, …}` |
| `layout/<layout id>/` | `perform_layout_operation` | `{"operation": …, …}` |
| `section/<section id>/` | `perform_section_operation` | `{"operation": …, …}`: the section's draft; `publish` publishes it; refused if the result holds a shared section |
| `theme/<theme id>/` | `perform_theme_operation` | `{"section": …, "theme": {…}, …}` |

Tree operations: `add_child`, `add_template`, `update_node`, `remove`, `move`,
`reorder`, `duplicate`, `paste`, `restore`, `save`, `publish`,
`detach_section`. Theme sections:
`token`, `token_add`, `breakpoint`, `style`, `style_add`, `preview` (these only
change the editor's working copy) and `save`.

| Operation | Body | Does |
| --- | --- | --- |
| `duplicate` | `nodeId` | Copies the node and its children (new ids) right after it |
| `detach_section` (pages, layouts) | `nodeId` | Replaces a `shared_section` element with a copy (new ids) of the section's published tree; 422 if the section is not published |
| `paste` | `parentId`, `tree`, `index`? | Inserts a copied branch (new ids) under `parentId`, at `index` or at the end |
| `restore` | `tree` | Replaces the whole tree (undo and redo); the root must stay the same |
| `preview` (theme) | `page`? | Changes nothing; returns the working copy's CSS, and with `page` (a page id, or `"sample"`) also the `html` of that preview page |
| `token`, `token_add` (theme) | `identifier`, `token` (`type`, `value`) | The value is checked as the theme checker does (a colour is `#RGB`, `#RGBA`, `#RRGGBB` or `#RRGGBBAA`) before the working copy changes; a bad one is a 422 naming the token |

Every theme operation but `save` and `preview` is refused (422, naming each
problem) when the working copy it produces has errors for the theme checker
(a style naming a token that does not exist, a forbidden value), so the
working copy the editor sends back is always valid. The theme editor never
changes its working copy itself: the Properties panel edits a copy of the
item and sends it, and added tokens and styles appear once the server's
answer (the new working copy) arrives.

Every tree answer carries the editor state: `nodes`, `children_mapping`,
`parent_mapping`, `html`, `root_node`, `published`, `selected_layout`, plus
`tree` (the whole tree in its stored form, `{"version": 1, "tree": {…}}`, which
the editor keeps for undo and copy) and `created_node` (the root of what
`add_child`, `add_template`, `duplicate`, `paste` or `detach_section` added,
else `null`).

`paste` and `restore` validate like the other operations: pasted nodes, and
restored nodes that differ from the current tree, must be valid for their
components. Unchanged nodes are not checked again, so an old problem does not
block undo.

### The contract (`mcms.editor.endpoints`)

Every endpoint is wrapped in `@editor_endpoint` and answers with a JSON object:

```text
{"ok": true, "events": [...], "nodes": {...}, "html": "...", ...}
{"ok": false, "error": "…", "code": "editor.operation_invalid", "error_id": "…", "events": [...]}
```

| Status | Code | When |
| --- | --- | --- |
| 401 / 403 | `editor.forbidden` | Not logged in / not an editor of this site |
| 405 | `editor.request_invalid` | Not a POST |
| 400 | `editor.request_invalid` | The body is not a JSON object |
| 404 | `editor.not_found` | The page, layout or theme does not exist |
| 422 | `editor.operation_invalid` | Bad input, or the result would be invalid; nothing saved |
| 500 | `editor.internal_error` | Unexpected; nothing saved; logged with `error_id` |

Tracebacks and exception text are sent only to superusers or when `DEBUG` is on;
the server log always has them.

### Validate before save (`mcms.editor.operations`)

A tree operation is applied to a copy of the tree. The copy's structure and the
values of the nodes the operation created or changed are validated; only then
is it saved. A failed operation therefore changes nothing. Problems elsewhere in
the tree do not block an unrelated edit; they show on the canvas instead.

To add an endpoint, write `function(request, call, **url_kwargs) -> dict` and
decorate it with `@editor_endpoint("area.name")`. Raise `EndpointError(status,
code, message)` for expected failures; use `call.events` for events.

## JavaScript

The editors are native ES modules (no build step), in
`static/mcms_editor/`:

| Folder | Contents |
| --- | --- |
| `core/` | Code without the DOM, tested with `node --test`: tree helpers (`tree.js`), property search matching (`search.js`), what data an element can read (`data.js`: contexts, Insert data choices, Context sources, pagination keys, URL parameters), values (`values.js`), the save queue (`queue.js`), undo history (`history.js`), shortcuts (`keys.js`), status text (`status.js`), theme tokens (`tokens.js`) |
| `shared/` | DOM code both editors use: the properties search (`panel_search.js`), status line and leave warning (`status.js`), the editor clipboard (`clipboard.js`), shortcuts (`shortcuts.js`), the shortcuts dialog (`help.js`) |
| `widgets/` | Reusable controls (`object_editor.js`, `style_editor.js`, `query_editor.js`) |
| `page/` | The page and layout editor; `main.js` is the entry point |
| `theme/` | The theme editor; `main.js` is the entry point |

Each module starts with `// @ts-check` and uses JSDoc types; the TypeScript
checker (`tsc --checkJs`) reports no errors. Inside `page/` and `theme/`:
`context.js` reads the data the page was rendered with, `state.js` holds the
mutable state (selection, drag state), and the other modules are named after
the panel or feature they handle.

### Saving, undo and the clipboard

- **Save queue.** Requests go through a queue (`core/queue.js`) and are sent
  one at a time, in order, so a change never overtakes an earlier one. Field
  edits wait (2 s in the page editor, 0.5 s in the theme editor) and a newer
  edit of the same thing replaces a waiting one. Save, publish, undo, redo,
  copy and duplicate first send everything that is waiting.
- **Status line** (`#save-status`): "Unsaved changes", "Saving…", "All changes
  saved" or "Not saved: <reason>". The page editor saves every change as a
  draft when the server accepts it; the theme editor keeps a working copy
  until **Save**.
- **Leave warning.** The browser asks before leaving while changes wait, are
  being sent, or failed (theme editor: also while the working copy is not
  saved).
- **Undo and redo** (`core/history.js`, up to 100 steps). The page editor keeps
  the stored tree from before each change and restores it with `restore`; a
  drag that needs `move` and `reorder` is one step. The theme editor keeps
  the working copy and asks for its CSS with `preview`. Undo goes through the
  server, so a refused undo changes nothing.
- **Duplicate, copy and paste** (page and layout editor). Copy keeps the
  branch in the browser's local storage, so it can be pasted into another
  page or layout. Paste puts it after the selected node, or at the end of
  the root. A node just added is selected.

### Editing on the canvas

- **In-place updates.** The canvas frame is written once. Each new rendering
  from the server replaces the page content inside the same document, so the
  scroll position stays and nothing flickers. A field change is shown at once
  where it can be (the tag, an attribute, the text) and the server's
  rendering follows. While text is edited on the canvas, a new rendering
  waits until the editing ends.
- **The Properties panel is not redrawn** by the answer to its own edit, so
  typing goes on undisturbed; it is redrawn after undo, moves and other
  changes.
- **Inline text editing** (`page/inline.js`). Double-click an element, or
  select it and press Enter or F2, to edit its text in place. Enter finishes
  (Ctrl/Cmd+Enter for long text), as does clicking elsewhere; Escape puts the
  old text back. Only plain text can be edited this way: not text with a data
  expression, not elements with child elements, and not nodes in or under a
  data context (they are drawn once per item).
- **Breadcrumbs** above the canvas show the path to the selected element;
  each step selects that element.
- **Data picker.** Text and link fields of a node that can read data (it or
  an ancestor has a data context with a name) get an "Insert data…" menu.
  It lists `--name--`, or for a database source its allowed fields
  (`--post.title--`), or for a paginated one `items` and `pagination.*`. The
  expression is inserted at the cursor.
- **Token picker.** In the style editor, a value field suggests the theme's
  tokens as `var(--…)`, those that suit the property first (colours for
  `color` and `background-color`, spacing for `margin`/`padding`/`gap`, …).
  The names come from the custom properties in the theme CSS.
- Choice fields send their values with their own type (`level` 2, not
  `"2"`): the field description has `values` next to `choices`.

### The style editor

An element's own style is edited in the **Style** box of its properties, in
three sections that open and close (`widgets/style_editor.js`):

| Section | Holds | Stored as |
| --- | --- | --- |
| Properties | CSS properties of the element | `properties` |
| States | Properties for `:hover`, `:focus-visible`… (**+ Add state**) | `states.<state>.properties` |
| Responsive | Properties from a theme breakpoint up (**+ Add breakpoint**) | `responsive.<breakpoint>.properties` |

Property names are suggested while typing; values suggest the theme's
tokens. A name or value that is not allowed is outlined and not sent; the
server checks the same rules (`check_element_style`). Empty states and
breakpoints are not saved. Parts of a style the editor does not show
(`extends`, a state inside a state) are kept.

### The data context editor

The **Data Context** box of an element's properties (`page/data_context.js`)
edits its data context. Changing the Type, Source or a query part saves at
once; typing saves after a pause.

| Type | Source input |
| --- | --- |
| Internal | A list of the registered data sources (choosing one fills in an empty Context name) |
| Context | A list of what the ancestors load (`--posts.items--` for a paginated one), or **Other expression…** |
| Json | A path among the static files |
| Search | An expression; default `--query.q--` |

The **Query** (`widgets/query_editor.js`) has a button for each part MCMS
knows, edited with its own inputs: **+ Lookup** (a field among the source's
`lookup_fields`, a value with Insert data), **+ Required** (a checkbox),
**+ Filter** (rows of field, operator, value), **+ Order** (rows of field,
direction), **+ Limit** (a number) and **+ Pagination** (key, number per
page). Any other key of the query is edited under **Other properties** (the
object editor) and kept.

Field menus in the properties:

- **Insert data…** (text, URL and number fields) lists, for each data
  context of the element and its ancestors, nearest first, its fields; a
  record read through a *Context* source has the fields of the source it
  comes from. A page with parameters (`/dests/<title>/`) adds `--url.title--`.
- A navigation button's `data-key` offers the page's pagination keys.
- Number fields take a number or a `--data expression--`; anything else is
  outlined and not sent.

The **Publish** button shows only when the page's draft differs from its
published version (the `published` flag of each operation's answer).

### Searching the properties

Both properties panels start with a search field (`shared/panel_search.js`,
matching in `core/search.js`: case, `-`, `_` and spaces do not matter, and
every word typed must appear). It filters only the elements marked as
properties (`data-search-label`), hiding or showing each whole, so a shown
property keeps its value fields and menus:

| Editor | Filtered by name | Always shown |
| --- | --- | --- |
| Page | The component's fields; the Style box (as "style") | The Data Context box (nothing inside it, or inside Style, is filtered) |
| Theme, tokens | Each token of the group (`text`, `text-muted`) | |
| Theme, styles | Each style property (`Display`, `Align-Items`); a group (Properties, a state) hides when none of its properties matches | The identifier |

The page editor keeps the search while the same element is selected; the
theme editor keeps it while items of the same kind are selected. The theme
editor lists tokens and style properties alphabetically (only the order
shown; the stored order is kept).

### The theme preview

The theme editor previews the working copy on the **sample page** by
default: `mcms.editor.theme_sample.theme_sample_tree()` builds it from the
component registry each time (so plugin components appear too), grouped by
category, with one sample per value of each *variant-like* choice field
(`variant`, `level`, `type`, `size`, `tone`, `direction`, `data-direction`,
or the field that chooses the HTML tag) and a `disabled` sample where there
is one. Parts (list items, table cells, options…) are shown inside their
parents; containers get sample content. It is never stored and uses no
layout. **Preview on** switches to a page of a site the user may edit
(`?page=<id>` on the editor URL), shown inside its layout.

### Shortcuts

Cmd instead of Ctrl on macOS. The **?** button (or the ? key) lists them.

| Keys | Does |
| --- | --- |
| Ctrl+Z / Ctrl+Shift+Z or Ctrl+Y | Undo / redo |
| Ctrl+S | Save |
| Ctrl+C / Ctrl+V / Ctrl+D | Copy / paste / duplicate the selected element |
| Delete or Backspace | Delete the selected element |
| Escape | Select the parent element |
| Alt+↑ / Alt+↓ | Move the selected element up or down |
| Enter or F2 | Edit the selected element's text on the canvas |
| ? | Show the shortcuts |

While typing in a field only Ctrl+S is taken over; the other keys keep their
usual meaning there. On a button Enter presses it, and inside a dialog Escape,
Delete and Enter belong to the dialog. The shortcuts also work with the focus
in the canvas. The theme editor has undo, redo, save and ?.

The editor supports current Chrome, Edge, Firefox and Safari.

### For plugin editor scripts

Plugin editor scripts are loaded with `defer` after the editor's modules, so
when they run:

- `window.MCMS_EDITOR` holds the page editor's data (`nodes`,
  `childrenMapping`, `parentMapping`, `rootNode`, `componentRegister`,
  `templates`, `selectedLayout`, …);
- `window.MCMS_THEME_EDITOR` holds the theme editor's;
- `window.ObjectEditor` and `window.MCMSEventConsole` are available.

## Static files and browser caches

The editor pages load MCMS scripts and styles with `{% mcms_asset %}`
(`{% static %}` plus `?v=<hash of the file's content>`), and declare an
import map (`{% mcms_import_map %}`) that gives each ES module of the editor
its versioned URL. A browser therefore loads new code as soon as a file
changes, also for modules imported by other modules, which a normal reload
does not refresh. The tags live in `mcms.editor.templatetags.mcms_assets`.

## Development

```bash
uv run pytest tests/editor
node --test tests/editor/js/*.test.mjs
```
