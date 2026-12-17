# mcms.editor

The page, layout and theme editors, and the endpoints their JavaScript calls.

## Pages

| URL (under the editor prefix) | View | Who |
| --- | --- | --- |
| `pages/<id>/edit/` | `PageEditorView` | Editors of the page's site |
| `layouts/<id>/edit/` | `LayoutEditorView` | Editors of the layout's site |
| `themes/<id>/edit/` | `ThemeEditorView` | Editors |

The canvas is rendered in `RenderMode.EDITOR`: a component that fails shows a
placeholder that can be selected and fixed or removed. Unknown ids are 404.

## Endpoints

| URL | Function | Body |
| --- | --- | --- |
| `tree/<page id>/` | `perform_tree_operation` | `{"operation": …, "layout"?: …, …}` |
| `layout/<layout id>/` | `perform_layout_operation` | `{"operation": …, …}` |
| `theme/<theme id>/` | `perform_theme_operation` | `{"section": …, "theme": {…}, …}` |

Tree operations: `add_child`, `add_template`, `update_node`, `remove`, `move`,
`reorder`, `duplicate`, `paste`, `restore`, `save`, `publish`. Theme sections:
`token`, `token_add`, `breakpoint`, `style`, `style_add`, `preview` (these only
change the editor's working copy) and `save`.

| Operation | Body | Does |
| --- | --- | --- |
| `duplicate` | `nodeId` | Copies the node and its children (new ids) right after it |
| `paste` | `parentId`, `tree`, `index`? | Inserts a copied branch (new ids) under `parentId`, at `index` or at the end |
| `restore` | `tree` | Replaces the whole tree (undo and redo); the root must stay the same |
| `preview` (theme) | — | Changes nothing; returns the working copy's CSS |

Every tree answer carries the editor state: `nodes`, `children_mapping`,
`parent_mapping`, `html`, `root_node`, `published`, `selected_layout`, plus
`tree` (the whole tree in its stored form, `{"version": 1, "tree": {…}}`, which
the editor keeps for undo and copy) and `created_node` (the root of what
`add_child`, `add_template`, `duplicate` or `paste` added, else `null`).

`paste` and `restore` validate like the other operations: pasted nodes, and
restored nodes that differ from the current tree, must be valid for their
components. Unchanged nodes are not checked again, so an old problem does not
block undo.

### The contract (`mcms.editor.endpoints`)

Every endpoint is wrapped in `@editor_endpoint` and answers with a JSON object:

```json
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
| `core/` | Code without the DOM, tested with `node --test`: tree helpers and data expressions (`tree.js`), values (`values.js`), the save queue (`queue.js`), undo history (`history.js`), shortcuts (`keys.js`), status text (`status.js`), theme tokens (`tokens.js`) |
| `shared/` | DOM code both editors use: status line and leave warning (`status.js`), the editor clipboard (`clipboard.js`), shortcuts (`shortcuts.js`), the shortcuts dialog (`help.js`) |
| `widgets/` | Reusable controls (`object_editor.js`) |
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

## Development

```bash
uv run pytest tests/editor
node --test tests/editor/js/*.test.mjs
```
