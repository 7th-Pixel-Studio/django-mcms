# ADR-015: MCMS Plugin System

- **Status:** Accepted; amended 2026-12-17 (see "Amendment 1" below, which takes precedence)
- **Date:** 16 November 2026
- **Package:** `mcms.plugins`

## Amendment 1 (2026-12-17, M6a)

These decisions replace the parts of the ADR below that they contradict.

1. **Two kinds of add-on.** Built-in extensions, which may contain Python, live
   in `mcms.contrib` and are installed as Django apps. Plugins stay
   declarative: no Python, no Django templates, no HTML.
2. **Where plugins come from.** Bundled plugins ship with MCMS
   (`mcms/plugins/bundled`, always on). Other plugins come from the
   7th Pixel Studio plugin store (reviewed by organisation members; M6b) or
   are uploaded as a ZIP by a superuser, at their own risk.
3. **Setting.** The installation root is `MCMS_PLUGINS_ROOT` (not
   `BASE_DIR / "mcms.plugins"`). It must be outside the code. Unset, plugins
   cannot be installed; bundled plugins still work.
4. **Assets are served, not copied.** §7.3–7.4 are withdrawn: nothing is
   copied into the static folders of `mcms` or `mcms.editor` (packages may be
   read-only, and copies went stale). `mcms.plugins.views.plugin_asset` serves
   declared scripts and styles from the plugin's folder at a URL holding the
   version and a checksum, so they can be cached for a year.
   `PluginAssetResolver` is removed.
5. **Package contents.** A package may only hold `plugin.json`, the declared
   resources and README, LICENSE or CHANGELOG files. Resource extensions are
   fixed per list; scripts and styles must be UTF-8; templates must be valid
   MCMS templates. ZIPs wrapped in a single folder are accepted.
6. **Database and admin.** Installed plugins have a record (source, reviewed,
   active, editor scripts allowed, checksum, installer). Which plugins are on
   is read from the database, so all processes agree. The admin (superusers
   only) uploads, turns on and off, and removes plugins.
7. **Dependencies are enforced** (§4.3, §10): a plugin is turned on only when
   its dependencies are on, and cannot be turned off or removed while an
   active plugin depends on it. Scripts load in dependency order.
8. **Editor assets of unreviewed plugins** load only when a superuser allows
   them for that plugin.
9. **Versions (M6c).** Installing another version updates a plugin; its
   history is recorded (`PluginVersionModel`) and the newest three versions
   keep their files, so a superuser can roll back. Templates of plugins that
   are on are offered in the editor as `<plugin>/<template>`.

## 1. Context

MCMS requires an extensibility mechanism that allows developers to introduce additional functionality without modifying the core CMS packages.

The system should support independently installable plugins that can provide reusable templates, frontend assets, and editor-specific assets.

Plugins should be distributable as ZIP archives or installable from local directories. They should also be independently versioned, allowing future upgrades, removal, and rollback without modifying the MCMS core installation.

The plugin system must integrate with the existing MCMS architecture, particularly:

- `mcms.core` for shared infrastructure and registries.
- `mcms.templates` for loading and interpreting JSON-based RenderTree templates.
- `mcms.render` for rendering functionality.
- `mcms.editor` for editor-specific extensions and assets.
- `mcms` for the main application's frontend assets.

The initial implementation should prioritize security, predictable installation, and a minimal plugin contract.

## 2. Decision

MCMS will implement a declarative plugin system in which plugins are independently packaged, versioned, and installed.

A plugin will consist of:

1. A required `plugin.json` manifest.
2. Optional JSON RenderTree template definitions.
3. Optional frontend JavaScript files.
4. Optional frontend CSS files.
5. Optional editor JavaScript files.
6. Optional editor CSS files.

Plugins will not execute Python code or introduce their own Django applications in the initial implementation.

All plugin templates will use the existing JSON RenderTree format and will be consumed through `mcms.templates`.

## 3. Plugin Package Structure

A plugin package will follow this structure:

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

The package structure is standardized as follows:

| Directory | Purpose |
|---|---|
| `templates/` | JSON RenderTree template definitions |
| `js/` | Frontend JavaScript |
| `css/` | Frontend CSS |
| `editor/js/` | Editor-specific JavaScript |
| `editor/css/` | Editor-specific CSS |

All resource paths declared in the manifest will be relative to their respective resource directories.

The plugin package must contain `plugin.json` at its root.

## 4. Plugin Manifest

Every plugin must provide a `plugin.json` manifest describing its metadata and resources.

Example:

```json
{
    "identifier": "contact_form",
    "name": "Contact Form",
    "version": "1.0.0",
    "author": "7th Pixel Studio",
    "description": "Provides reusable contact form templates.",
    "templates": [
        "contact_form.json"
    ],
    "js": [
        "contact_form.js"
    ],
    "css": [
        "contact_form.css"
    ],
    "editor_js": [
        "contact_form_editor.js"
    ],
    "editor_css": [
        "contact_form_editor.css"
    ],
    "dependencies": []
}
```

### 4.1 Required metadata

| Property | Description |
|---|---|
| `identifier` | Unique machine-readable plugin identifier |
| `name` | Human-readable plugin name |
| `version` | Plugin version |
| `author` | Plugin author |
| `description` | Plugin description |

### 4.2 Resource declarations

The manifest may declare the following resource lists:

- `templates`
- `js`
- `css`
- `editor_js`
- `editor_css`

All resource lists are optional and default to empty lists.

### 4.3 Dependencies

The manifest will retain a `dependencies` property containing a list of plugin identifiers required by the plugin.

Dependency resolution and enforcement will be implemented as a later extension of the plugin management system.

### 4.4 Manifest validation

The `PluginManifestLoader` will be responsible for:

- Reading and parsing `plugin.json`.
- Rejecting malformed JSON.
- Rejecting duplicate JSON keys.
- Rejecting unexpected manifest properties.
- Validating required metadata.
- Validating identifier and version formats.
- Enforcing metadata length limits.
- Validating resource declarations.
- Rejecting duplicate resource declarations.
- Validating resource paths.
- Confirming that every declared resource exists and is a regular file.
- Enforcing manifest and resource size limits.

The loader will produce an `MCMSPlugin` instance only after successful validation.

## 5. Plugin Definition

Plugins will be represented internally using an `MCMSPlugin` dataclass.

Proposed definition:

```python
"""Plugin definitions for django-mcms."""

from dataclasses import dataclass, field


@dataclass
class MCMSPlugin:
    """Represents an installed MCMS plugin."""

    identifier: str
    name: str
    version: str
    author: str
    description: str

    templates: list[str] = field(default_factory=list)
    js: list[str] = field(default_factory=list)
    css: list[str] = field(default_factory=list)

    editor_js: list[str] = field(default_factory=list)
    editor_css: list[str] = field(default_factory=list)

    dependencies: list[str] = field(default_factory=list)
```

The plugin definition will contain metadata and declared resources only.

Installation paths and filesystem-specific information will not be stored on the plugin object. These will be managed centrally through plugin configuration and asset resolution.

## 6. Plugin Installation

The `PluginInstaller` will support two installation sources:

1. A local plugin directory.
2. A ZIP archive containing a plugin package.

Installation will follow a staged process:

1. Accept the installation source.
2. Extract the archive when the source is a ZIP file.
3. Validate the package structure.
4. Load and validate the manifest.
5. Validate all declared resources.
6. Prepare the installation directory.
7. Move the validated plugin into its final installation location.
8. Clean up temporary installation data.

The installer must not publish a partially installed plugin.

### 6.1 Installation directory

The plugin installation root will be configured globally through:

```python
MCMS_PLUGINS_ROOT = BASE_DIR / "mcms.plugins"
```

Each plugin will be installed into an identifier and version-specific directory.

```text
MCMS_PLUGINS_ROOT/
├── contact_form/
│   └── 1.0.0/
│       ├── plugin.json
│       ├── templates/
│       ├── js/
│       ├── css/
│       └── editor/
│           ├── js/
│           └── css/
└── testimonials/
    └── 1.0.0/
        ├── plugin.json
        └── ...
```

This structure allows multiple plugin versions to coexist.

### 6.2 Installation safety

The installer must protect the application against malicious or malformed packages.

It must:

- Reject directory traversal paths.
- Reject absolute resource paths.
- Reject symbolic links.
- Reject unsupported filesystem entries.
- Reject duplicate archive entries and conflicting paths.
- Enforce maximum archive size.
- Enforce maximum extracted file count.
- Enforce maximum individual file size.
- Enforce maximum total extracted size.
- Validate the package before publishing it.
- Use a temporary staging directory.
- Publish installations atomically where supported.
- Clean up temporary files following failed installations.
- Prevent overwriting unrelated files or existing installations.

Installation failures must raise meaningful plugin-specific exceptions.

## 7. Plugin Asset Resolution

The `PluginAssetResolver` will be responsible for locating plugin resources and making static assets available to the appropriate MCMS applications.

It will provide the following operations:

### 7.1 `resolve_plugin(plugin: MCMSPlugin)`

Accepts an `MCMSPlugin` instance and resolves all resources declared by that plugin.

It will iterate over the plugin's resource declarations and delegate individual resolution to `resolve_file()`.

The result should preserve the resource category so that templates, frontend assets, and editor assets remain distinguishable.

### 7.2 `resolve_file(plugin, resource_type, filename)`

Resolves a specific plugin resource and returns its absolute filesystem path.

Supported resource types:

- `templates`
- `js`
- `css`
- `editor_js`
- `editor_css`

Resource resolution must use the globally configured plugin installation root and validate that the requested file exists within its expected resource directory.

### 7.3 Static asset directories

Plugin static resources will be managed under a dedicated static directory within the plugin root.

The resolver will also discover the static source directories of the main `mcms` and `mcms.editor` Django applications through Django's application registry.

These application paths will be resolved during `PluginAssetResolver` initialization and retained by the resolver instance.

### 7.4 `initiate_plugins()`

This operation will ensure that the required plugin static assets are available in their respective application static directories.

It will:

- Identify frontend resources that belong in the `mcms` application.
- Identify editor resources that belong in `mcms.editor`.
- Check whether the destination files exist.
- Copy missing files to their corresponding destinations.
- Preserve existing destination files.

Version-aware synchronization and automatic replacement of existing assets are outside the initial implementation.

JSON templates will remain plugin resources and will not be copied into application static directories.

## 8. Plugin Registry

MCMS will use a plugin registry to track plugin definitions made available to the application.

The registry will extend the existing `mcms.core.Registry` implementation.

```python
"""Registry for MCMS plugins."""

from mcms.core import Registry


class PluginRegistry(Registry):
    """Registry containing registered MCMS plugins."""
```

The registry will follow the existing `Registry` contract:

```python
registry.register(name, item)
```

The registry will not introduce a separate registration interface or singleton behavior.

Plugin discovery, persistence, activation, and registry population will be handled by the plugin management layer when those capabilities are implemented.

## 9. Security and Validation

Security is a primary consideration because plugin packages may originate from external developers.

The plugin system will initially enforce the following restrictions:

- Plugins cannot provide executable Python code.
- Plugins cannot provide Django templates.
- Plugins cannot provide arbitrary HTML files.
- Plugins cannot provide editor HTML files.
- Only declared resource types are supported.
- All package paths must remain within their designated installation directories.
- All declared resources must pass manifest validation.
- Archive extraction must not permit filesystem traversal.
- Installation must not expose incomplete packages.

JavaScript and CSS are treated as plugin-provided assets and must be loaded only through the MCMS plugin asset management mechanism.

## 10. Deferred Functionality

The following features are intentionally outside the initial implementation:

| Feature | Reason |
|---|---|
| Python plugin execution | Avoid executing arbitrary third-party Python code |
| Plugin-provided Django applications | Keep initial plugin integration independent of Django app installation |
| Django template support | Templates use the MCMS JSON RenderTree format |
| Arbitrary HTML resources | Rendering remains controlled by MCMS |
| Editor HTML resources | Editor extensions use the existing editor architecture |
| Dependency resolution | Dependencies are recorded but not enforced initially |
| Plugin database models | Installation and validation are implemented first |
| Plugin administration interface | To be built after the underlying management layer |
| Plugin activation/deactivation workflow | Requires the future management and registry integration |
| Version-aware asset synchronization | Existing static files are not overwritten initially |
| Automatic plugin updates | Deferred until installation and version management are established |
| Plugin marketplace | Not required for the initial local/ZIP installation workflow |

## 11. Consequences

### Positive consequences

- Plugins can be distributed independently of MCMS.
- The core CMS remains independent of third-party plugin code.
- JSON RenderTree templates integrate with the existing template architecture.
- Plugin versions can coexist.
- Installation can be validated before publication.
- Frontend and editor assets have distinct destinations.
- The manifest provides a predictable contract for plugin developers.
- The system can be extended later with activation, dependency resolution, administration, and updates.

### Negative consequences

- Plugin developers must follow a strict package structure.
- Plugins cannot extend server-side Python functionality in the initial implementation.
- Static assets require an additional publishing step.
- Plugin activation and dependency management will require subsequent implementation.
- Existing static files will not automatically synchronize when a plugin is upgraded.

## 12. Implementation Components

The initial implementation will contain the following main components:

| Component | Responsibility |
|---|---|
| `MCMSPlugin` | Internal plugin definition |
| `PluginManifestLoader` | Manifest parsing and validation |
| `PluginInstaller` | Safe installation from directories and ZIP archives |
| `PluginAssetResolver` | Plugin resource resolution and static asset publishing |
| `PluginRegistry` | Registry of registered plugin definitions |
| Plugin exceptions | Consistent error reporting |
| Plugin limits | Centralized package and metadata limits |

## 13. Final Decision Summary

MCMS will use a declarative, manifest-driven plugin architecture.

Plugins will be versioned packages containing JSON RenderTree templates and optional frontend/editor JavaScript and CSS resources. Installation will be performed through a secure installer that validates packages before publishing them to a globally configured plugin root.

Plugin resources will be resolved centrally, while static assets will be published to the appropriate MCMS application directories.

The initial implementation will not execute Python code, load Django templates, or provide arbitrary HTML resources. Advanced plugin management features will be introduced incrementally without changing the fundamental plugin package contract.