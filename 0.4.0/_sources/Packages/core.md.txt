# mcms.core

Shared foundations every other MCMS package builds on. It depends on no
other MCMS package.

| Part | Module | Contents |
| --- | --- | --- |
| Exceptions | `mcms.core.exceptions` | `MCMSError` and the shared categories (ADR-004) |
| Registries | `mcms.core.registry` | `Registry[T]`, the base of every MCMS registry |
| Events | `mcms.core.events`, `event_collector`, `event_codes` | Reporting problems without stopping |
| Settings | `mcms.core.settings` | `mcms_settings`: typed access to `MCMS_*` settings |
| Permissions | `mcms.core.permissions` | Who is an editor; view decorators |
| System checks | `mcms.core.checks` | Checks of the `MCMS_*` settings |
| Base models | `mcms.core.models` | Abstract models with UUID keys, timestamps, ordering, publishing; `OrderedJSONField` |

## Exceptions

`MCMSError` is the base of every MCMS exception. The shared categories:

| Exception | Purpose |
| --- | --- |
| `ConfigurationError` | Invalid or unusable configuration |
| `RegistryError` | Registry misuse; `RegistryItemAlreadyRegisteredError`, `RegistryItemNotFoundError` |
| `ValidationError` | Invalid input that is not a Django form or model error |
| `SerializationError` | Data that cannot be read or written |
| `DependencyError` | A missing or incompatible dependency |

Each package adds its own (see [API: exceptions](../API/python.md#exceptions)).

## Registries

```python
registry.register(name, item)
registry.get(name)
```

A registry maps names to items. Registering a name twice and getting a
missing name raise. Package registries add typed helpers
(`register_component`, `register_template`) but keep this contract.

## Events

An operation that can partly fail (rendering a page, an editor request)
reports what happened as events instead of stopping at the first problem.

- `MCMSEvent`: `severity`, `code`, `message`, `operation`, and a unique `id`
  (the *error id*); optionally `details`, `traceback`, `node_id`,
  `component_id`, `field`.
- `MCMSEventCollector`: create **one per request or operation**. `emit()`
  records an event and logs warnings and errors to the `mcms.events` logger
  with the error id, so a problem shown in the editor can be found in the log.
  `serialize(include_traceback=...)` leaves tracebacks out unless asked.
- `EventCode`: every code MCMS uses, as `area.problem`. Codes are never
  renamed or reused; the list is in [API: codes](../API/codes.md).

## Settings

`mcms_settings.PAGE_TITLE` reads `MCMS_PAGE_TITLE`, validated, with its
default. Settings read this way are declared in `mcms.core.definitions`; an
undeclared name raises `AttributeError`. (Packages with settings of their
own, such as files and plugins, read them in their own `settings` or
`validation` module.) All settings: [API: settings](../API/settings.md).

## Permissions

`is_editor(user)`: active staff who are superusers or in the **MCMS
Editors** group. `migrate` creates the group with the permissions editors
need (`ensure_editors_group`). Per-site permission is in
[mcms.sites](sites.md).

## OrderedJSONField

`mcms.core.models.OrderedJSONField` is a `JSONField` whose objects keep the
order of their keys on every database. Postgres stores JSON as `jsonb`,
which sorts the keys of each object; MCMS relies on their order in themes
(styles become CSS rules in that order), render trees and form
submissions. The field stores objects as lists of `[key, value]` pairs
inside a small wrapper and reads them back as ordinary dicts. Values
stored before (plain JSON) are read as they are and written in the new
form when next saved. JSON lookups (`styles__header`) do not work on these
fields; read them through the model.

## Development

```bash
uv run pytest tests/core
```
