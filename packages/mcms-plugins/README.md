# MCMS Plugins

`mcms_plugins` provides a declarative plugin system for extending MCMS without modifying core packages or executing plugin-provided Python code.

Plugins are independently packaged and versioned. They may provide JSON RenderTree templates and optional frontend or editor assets.

## Responsibilities

- Define the `MCMSPlugin` plugin metadata and resource declarations.
- Load and validate `plugin.json` manifests.
- Install plugins from ZIP archives or local directories.
- Validate package structure and declared resources.
- Safely stage and publish plugin installations.
- Resolve plugin templates and static assets.
- Provide a plugin registry based on the shared `mcms_core.Registry` contract.

## Plugin package

A plugin package contains a root `plugin.json` manifest and optional resource directories:

```text
contact_form/
├── plugin.json
├── templates/
│   └── contact_form.json
├── js/
│   └── contact_form.js
├── css/
│   └── contact_form.css
└── editor/
    ├── js/
    │   └── contact_form_editor.js
    └── css/
        └── contact_form_editor.css
```

Supported resource categories:

| Manifest property | Resource directory | Purpose |
|---|---|---|
| `templates` | `templates/` | JSON RenderTree template definitions |
| `js` | `js/` | Frontend JavaScript |
| `css` | `css/` | Frontend CSS |
| `editor_js` | `editor/js/` | Editor JavaScript |
| `editor_css` | `editor/css/` | Editor CSS |

Plugins do not provide Python code, Django applications, Django templates, arbitrary HTML, or editor HTML in the initial architecture.

## Manifest

Every plugin has a `plugin.json` manifest. Required metadata includes:

- `identifier`
- `name`
- `version`
- `author`
- `description`

Optional resource lists include `templates`, `js`, `css`, `editor_js`, and `editor_css`. The `dependencies` list records required plugin identifiers; dependency resolution and enforcement are deferred.

The manifest loader validates JSON, duplicate keys, allowed properties, metadata, resource declarations, paths, file existence, and configured size limits before producing an `MCMSPlugin`.

## Installation

The installer accepts a local directory or ZIP archive. It validates the package in a staging location before publishing it to the installation root. Installation must not expose a partially installed plugin.

The ADR defines an identifier/version directory structure so multiple versions can coexist.

## Global configuration

The plugin ADR explicitly defines the global installation root:

```python
MCMS_PLUGINS_ROOT = BASE_DIR / "mcms_plugins"
```

This is the only named global path in the supplied plugin ADR. In the application, `BASE_DIR` and the location where `MCMS_PLUGINS_ROOT` is exposed must be verified against the actual `apps/` configuration. Use the project's established import path rather than assuming a module name.

## Asset resolution

`PluginAssetResolver` provides:

- `resolve_plugin(plugin: MCMSPlugin)` to resolve declared plugin resources.
- `resolve_file(plugin, resource_type, filename)` to resolve one declared resource to an absolute path.
- `initiate_plugins()` to make frontend assets available to the main `mcms` app and editor assets available to `mcms_editor`.

The plugin ADR specifies that the resolver discovers the static directories of the `mcms` and `mcms_editor` Django applications through Django's app registry. Missing assets are copied to the corresponding app static directory; existing destination files are preserved. Version-aware synchronization is deferred.

JSON templates remain plugin resources and are not copied into static directories. They are consumed through `mcms_templates`.

## Plugin registry

`PluginRegistry` extends `mcms_core.Registry` and follows the shared `register(name, item)` contract. It does not introduce a new registration API or singleton behaviour. Discovery, persistence, activation, and registry population are future management-layer concerns.

## Architectural integrations

| Package / application | Relationship |
|---|---|
| `mcms_core` | Shared registry and exception infrastructure |
| `mcms` application | Receives frontend plugin assets |

## Security boundaries

The installer must reject unsafe paths, absolute paths, traversal, symbolic links, unsupported entries, duplicate/conflicting archive paths, and packages exceeding configured archive/file/count/total-size limits. It uses staging and atomic publication where supported, and cleans up after failed installations.

JavaScript and CSS are plugin-provided assets and must be loaded through the MCMS asset-management mechanism.

## Deferred functionality

Python execution, plugin-provided Django apps, dependency enforcement, database models, administration UI, activation/deactivation workflows, version-aware asset synchronization, and automatic upgrade/rollback behaviour are not guaranteed by the initial ADR.

## Dependencies

### Architectural integrations

See the integration table. `mcms_core`, `mcms_templates`, `mcms_render`, and the two host applications have distinct responsibilities; do not collapse them into the plugin package.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest packages/mcms-plugins/tests
```

Run Ruff and mypy using the repository's configured commands.
