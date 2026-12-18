# Codes

## Event codes

Events (`mcms.core.events.MCMSEvent`) carry a code from
`mcms.core.event_codes.EventCode`. Codes are never renamed or reused, so
logs and alerts can match on them.

| Code | Severity | Meaning |
| --- | --- | --- |
| `render.tree_invalid` | fatal | The page's tree is broken (cycle, missing root, orphan); the page is answered with 500 |
| `render.component_unknown` | error | An element uses a component that is not installed; it is left out |
| `render.node_invalid` | error | An element's values do not match its component; it is left out |
| `render.node_failed` | error | An element failed to render; it is left out |
| `render.style_failed` | warning | An element's style could not be compiled; it is rendered without it |
| `render.attribute_unresolved` | warning | An attribute's data could not be resolved; the attribute is left out |
| `render.attribute_unsafe` | warning | A URL attribute would run code; it is left out |
| `render.content_unresolved` | warning | Content data could not be resolved; the content is empty |
| `render.data_context_failed` | warning | A data context (query) failed; the element uses its parent's data |
| `editor.request_invalid` | error | A request to an editor endpoint was not a POST with a JSON object |
| `editor.not_found` | error | The page, layout or theme does not exist |
| `editor.forbidden` | error | Not logged in, or not an editor of this site |
| `editor.operation_invalid` | error | The operation's input or result was invalid; nothing was saved |
| `editor.operation_succeeded` | success | The operation was saved |
| `editor.internal_error` | error | An unexpected error; nothing was saved |
| `form.handler_failed` | error | A form handler raised an exception |

Warnings and errors are logged to the `mcms.events` logger with the event's
id, which the editor and error pages show.

## System checks

Reported by `manage.py check` (and before `runserver`, `migrate`…). Silence
one with `SILENCED_SYSTEM_CHECKS` if you are sure.

| Id | Level | Meaning |
| --- | --- | --- |
| `mcms.E001` | error | An `MCMS_*` setting has an invalid value |
| `mcms.E004` | error | A required `MCMS_*` setting is empty |
| `mcms.E101` | error | `django.contrib.sites` is not installed |
| `mcms.W002` | warning | An `MCMS_*` setting is deprecated |
| `mcms_plugins.I001` | info | `MCMS_PLUGINS_ROOT` is not set: only bundled plugins work |
| `mcms_plugins.E001` | error | `MCMS_PLUGINS_ROOT` is inside the MCMS code |
| `mcms_plugins.W001` | warning | `MCMS_PLUGINS_ROOT` is not writable |

`mcms.E002`, `mcms.E003` and `mcms.W001` are not reported by this version; they will not be reused for anything else.
