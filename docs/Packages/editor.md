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
`reorder`, `save`, `publish`. Theme sections: `token`, `token_add`,
`breakpoint`, `style`, `style_add` (preview only) and `save`.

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

## Development

```bash
uv run pytest tests/editor
```
