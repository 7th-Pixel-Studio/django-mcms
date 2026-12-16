# MCMS Core

`mcms.core` provides shared infrastructure and foundational abstractions used across the Modular CMS packages. It is intended to contain cross-cutting primitives rather than features belonging to a specific CMS domain.

## Responsibilities

The ADRs establish the following shared concerns:

- Common exception hierarchy.
- Shared registry abstraction and its registration contract.
- Foundational infrastructure used by higher-level packages.

Package-specific behaviour should remain in the package that owns that domain.

## Registry contract

MCMS registries follow the shared registration convention:

```python
registry.register(name, item)
```

A registry associates a name with an item. Package-specific registries may extend the common registry, but should not introduce incompatible registration conventions or assume singleton behaviour unless a separate decision explicitly establishes it.

## Exception hierarchy

The exception ADR defines `MCMSError` as the common MCMS exception base and identifies these categories:

| Exception | Purpose |
|---|---|
| `MCMSError` | Base exception for MCMS errors |
| `ConfigurationError` | Invalid or unusable configuration |
| `RegistryError` | Registry-related failures |
| `ValidationError` | Invalid domain or input data |
| `SerializationError` | Serialization and deserialization failures |
| `DependencyError` | Missing or invalid dependencies |

Use the package's actual exported names and constructor signatures as defined by the implementation.

## Events

An operation that can partly fail (rendering a page, an editor request) reports
what happened as events instead of stopping at the first problem.

- `MCMSEvent`: `severity`, `code`, `message`, `operation`, and a unique `id`
  (the *error id*); optionally `details`, `traceback`, `node_id`,
  `component_id`, `field`.
- `MCMSEventCollector`: create **one per request or operation**. `emit()`
  records an event and logs warnings and errors to the `mcms.events` logger
  with the error id, so a problem shown in the editor can be found in the log.
  `serialize(include_traceback=...)` leaves tracebacks out unless asked.
- `EventCode` (`mcms.core.event_codes`): every code MCMS uses, as
  `area.problem`. Codes are never renamed or reused. Rendering codes are listed
  in [render](render.md#when-something-fails), editor codes in
  [editor](editor.md#the-contract-mcmseditorendpoints).

## Architectural integrations

`mcms.core` is a foundational package. Other MCMS packages may depend on it for shared abstractions such as registries and exceptions. It should not depend on higher-level packages such as the editor, pages, templates, or rendering implementation.

```text
Higher-level MCMS packages
       |
       v
   mcms.core
```

## Application configuration

The ADRs do not define a global application setting or path for `mcms.core`. It should not require the host `apps/` directory merely to use its foundational Python abstractions. Add application-specific references only if the implementation introduces a documented integration.

## Dependencies

### Events

An operation that can partly fail (rendering a page, an editor request) reports
what happened as events instead of stopping at the first problem.

- `MCMSEvent`: `severity`, `code`, `message`, `operation`, and a unique `id`
  (the *error id*); optionally `details`, `traceback`, `node_id`,
  `component_id`, `field`.
- `MCMSEventCollector`: create **one per request or operation**. `emit()`
  records an event and logs warnings and errors to the `mcms.events` logger
  with the error id, so a problem shown in the editor can be found in the log.
  `serialize(include_traceback=...)` leaves tracebacks out unless asked.
- `EventCode` (`mcms.core.event_codes`): every code MCMS uses, as
  `area.problem`. Codes are never renamed or reused. Rendering codes are listed
  in [render](render.md#when-something-fails), editor codes in
  [editor](editor.md#the-contract-mcmseditorendpoints).

## Architectural integrations

This package is intended to be a low-level dependency for other MCMS packages. Avoid introducing dependencies on domain-specific packages.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest tests/core
```

Run Ruff and mypy using the repository's configured commands.
