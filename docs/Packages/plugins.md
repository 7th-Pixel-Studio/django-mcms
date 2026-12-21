# mcms.plugins

Declarative plugins: packages of MCMS templates, scripts and styles for the
public site and the editor. A plugin never contains Python code (built-in
extensions with code belong in `mcms.contrib`; see ADR-015).

## Kinds of plugins

| Kind | Where | State |
| --- | --- | --- |
| Bundled | `mcms/plugins/bundled/<identifier>/<version>/` | Always on; cannot be replaced or removed; listed at the top of **MCMS Plugins › Plugins** |
| Uploaded | `MCMS_PLUGINS_ROOT/<identifier>/<version>/` | Installed off; not reviewed |
| Store | `MCMS_PLUGINS_ROOT/<identifier>/<version>/` | Installed off; reviewed by 7th Pixel Studio |

Installed plugins have a database record (`PluginModel`): source, reviewed,
active, "allow editor scripts", checksum, who installed it and when. Every
process reads which plugins are on from the database, so turning a plugin on
or off applies to all of them at once.

## Settings

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_PLUGINS_ROOT` | unset | Folder for installed plugins: outside your code, writable by the web server, the same for every process. Unset, plugins cannot be installed (bundled ones still work). |
| `MCMS_PLUGINS_MAX_UPLOAD_SIZE` | 20 MiB | Largest ZIP accepted from the admin |
| `MCMS_PLUGIN_STORE_URL` | the store's `index.json` on GitHub | Where the store index is read (HTTPS); `None` turns the store off |
| `MCMS_PLUGIN_STORE_TIMEOUT` | 10 | Seconds to wait for the store (downloads: 6 times as long) |
| `MCMS_PLUGIN_STORE_CACHE` | 3600 | Seconds the store index is kept (Django's cache) |

`manage.py check` reports `mcms_plugins.I001` (root unset), `mcms_plugins.E001`
(root inside the MCMS code) and `mcms_plugins.W001` (root not writable).

## The package

```text
example/
├── plugin.json
├── templates/example.json      MCMS templates (JSON, the mcms.templates format)
├── js/example.js               scripts for the public site
├── css/example.css             styles for the public site
├── editor/js/example_editor.js scripts for the editor
├── editor/css/example.css      styles for the editor
└── README.md, LICENSE, CHANGELOG.md   (optional)
```

```json
{
  "identifier": "example",
  "name": "Example",
  "version": "1.0.0",
  "author": "7th Pixel Studio",
  "description": "What it does.",
  "templates": ["example.json"],
  "js": ["example.js"],
  "css": ["example.css"],
  "editor_js": ["example_editor.js"],
  "editor_css": [],
  "dependencies": [],
  "settings": {},
  "requires_mcms": ">=0.3.0"
}
```

- `identifier`: lower case letters, digits and `_`, starting with a letter.
  The bundled identifiers (`mcms_form`, `mcms_menu`, `mcms_motion`, `mcms_navigation`, `mcms_popup`) are
  reserved.
- `version`: `MAJOR.MINOR.PATCH`.
- Resource lists name files inside their folder; sub-folders are allowed
  (`"js": ["parts/menu.js"]`).
- `dependencies`: identifiers of plugins that must be on first.
- `settings`: what a superuser can set per site (see [Plugin settings](#plugin-settings)).
- `requires_mcms` (optional, since 0.3.0): the MCMS versions the plugin works
  with, as comparisons separated by commas: `">=0.3.0"`,
  `">=0.3.0, <2.0.0"` (operators `>=`, `>`, `<=`, `<`, `==`). A plugin
  whose requirement the running MCMS does not meet is refused when checked
  or installed, saying which version it needs; one that is already on is
  left out of pages and logged (for example after going back to an older
  MCMS). Declare it whenever the plugin uses something added after 0.2.0
  (settings, plugin hooks).

MCMS 0.2.0 refuses keys it does not know, including `requires_mcms`, so a
plugin that declares it cannot be installed there; that refusal is safe,
only less clear.

A ZIP may have `plugin.json` at its top level or inside a single folder (as
GitHub and most ZIP tools make them); store releases may name a deeper folder
(`path`). `__MACOSX` folders and `.DS_Store` files
are ignored, and so is version-control data (`.git`, `.hg`, `.svn`), so a
plugin can be checked or installed straight from its clone; the checksum
is then the same as for GitHub's archive of that commit. Other repository
files (`.gitignore`, `.github/`) are refused like any undeclared file:
keep them out of a plugin at the top of its repository, or put the plugin
in a folder of the repository and name it with `path` (`--path` on the
command line).

## Plugin settings

A plugin declares settings under `"settings"`, by name. Each is an MCMS
content field ([mcms.content](content.md)), checked when the plugin is
checked or installed:

```json
"settings": {
  "message": {"type": "long_text", "label": "Message", "default": "We use cookies.", "max_length": 500},
  "position": {"type": "choice", "default": "bottom",
               "choices": [{"value": "bottom", "label": "Bottom"}, {"value": "top", "label": "Top"}]},
  "background": {"type": "color", "default": "#111827"},
  "days": {"type": "integer", "default": 180, "minimum": 1, "maximum": 3650},
  "ends": {"type": "datetime", "help_text": "When the offer ends."}
}
```

| Key | Types | Meaning |
| --- | --- | --- |
| `type` | all | `text`, `long_text`, `integer`, `float`, `boolean`, `choice`, `color`, `url`, `email`, `date`, `time`, `datetime` |
| `label`, `help_text` | all | Shown in the admin (at most 100 and 500 characters); the label defaults to the name |
| `default` | all | The value until a site sets one; checked like any value |
| `required` | all | The value cannot be emptied; needs a `default` |
| `max_length` | `text`, `long_text`, `url`, `email` | Longest value (at most 5000, the default) |
| `minimum`, `maximum` | `integer`, `float` | Bounds |
| `choices` | `choice` | `[{"value": …, "label": …}]`, values text or whole numbers |

Names are lowercase letters, digits and `_` (at most 40 characters, at most
40 settings). Settings are **public**: every value is sent to visitors'
browsers, so names that look like a secret (`password`, `secret`, `token`,
`api_key`, `private`, `credential`) are refused, and a plugin must never ask
for one. A `url` accepts full addresses and site paths (`/privacy/`, `#top`,
`mailto:`), never `javascript:`.

Values are set per site, by superusers, in **MCMS Plugins › Plugin
settings** (`PluginSettingsModel`, one row per site and plugin). Empty
values, values the plugin no longer accepts, and settings a site has not set
use the default; values of settings the plugin no longer declares are
ignored. `PluginManager.settings_for(site_id)` returns
`{plugin: {setting: value}}` for the plugins that are on (dates and times as
ISO text).

On every page of the site, the values reach the plugin three ways:

| Where | How |
| --- | --- |
| Page text and templates | `--plugin.<plugin>.<setting>--`, like any data (escaped) |
| Scripts | `window.MCMS.pluginSettings("<plugin>")`, from a JSON element written before the plugins' scripts |
| Styles | Colour and number settings as custom properties on `:root`: `var(--plugin-<plugin>-<setting>)`, `_` written as `-` |

## Checks when installing

Nothing is installed unless every check passes (the package is prepared in
`MCMS_PLUGINS_ROOT/.staging` and renamed into place):

- **Manifest:** valid UTF-8 JSON object, no duplicate or unknown keys, the
  required metadata, length limits, identifier and version format.
- **Files:** only `plugin.json`, the declared resources, and README, LICENSE
  or CHANGELOG files. So no server code, no HTML, nothing undeclared.
- **Resources:** the right extension for their list (`.json` templates, `.js`
  or `.mjs` scripts, `.css` styles); scripts and styles are UTF-8 text;
  templates are valid MCMS templates whose components are installed and
  whose values suit them (required values present, choices valid).
- **Paths and entries:** no absolute paths, `..`, back-slashes, links, special
  files, encrypted entries, or file/folder collisions.
- **Sizes:** at most 1,000 files, 20 MiB a file, 100 MiB in all, compression
  ratio at most 100 (ZIP bombs), and the upload within
  `MCMS_PLUGINS_MAX_UPLOAD_SIZE`.
- **Identity:** not a bundled identifier; not a version that is already
  installed (another version of an installed plugin is an update, below).

## The plugin store

The store is the repository
[`7th-Pixel-Studio/mcms-plugin-store`](https://github.com/7th-Pixel-Studio/mcms-plugin-store).
Its `index.json` lists reviewed releases; a release is merged only after an
organisation member has reviewed the plugin's files. Each release pins:

| Key | Meaning |
| --- | --- |
| `repository` | The plugin's GitHub repository, `owner/name` |
| `commit` | The reviewed commit: a full 40-character SHA (never a branch or tag) |
| `path` | The plugin's folder in the repository (`""` for the top) |
| `sha256` | The digest of the plugin's files (below) |
| `requires_mcms` | Optional: the release's `requires_mcms`, so sites can tell before downloading |

Installing from the store (admin: **Plugins › Plugin store › Install**, or
`manage.py mcms_plugins install-store <identifier>`):

1. The index is read over HTTPS (kept for `MCMS_PLUGIN_STORE_CACHE` seconds;
   "Refresh the list" reads it again).
2. The pinned commit is downloaded from
   `https://codeload.github.com/<repository>/zip/<commit>` (HTTPS only, no
   redirects, at most 50 MiB, with a timeout).
3. The plugin's folder goes through the usual package checks.
4. Its identifier and version must be the release's, and its digest the
   listed `sha256`; otherwise nothing is installed. So a change to the
   plugin's repository after the review never reaches a site.
5. It is recorded as a reviewed store plugin, turned off.

The latest version is installed (or `--version`); if the plugin is installed,
this updates it (below). The latest version is the newest release whose
`requires_mcms` the running MCMS meets: a site never gets an update it cannot
use. A release it does not meet is shown with **Needs MCMS …** and refused
before anything is downloaded.

**The digest** is SHA-256 over the package's files sorted by path, each fed
as its UTF-8 path, a zero byte, and the SHA-256 of its bytes (`.DS_Store` and
`Thumbs.db` left out). It does not depend on how the files were zipped. Get it
with `manage.py mcms_plugins check <zip or folder> [--path folder]`, or the
store's `scripts/check_index.py --digest <folder>`.

## Command line

```bash
manage.py mcms_plugins list
manage.py mcms_plugins check PACKAGE [--path FOLDER]      # checks, prints the digest
manage.py mcms_plugins install PACKAGE [--activate]       # a ZIP or folder (not reviewed)
manage.py mcms_plugins store [--refresh]
manage.py mcms_plugins install-store IDENTIFIER [--version X.Y.Z] [--activate]
manage.py mcms_plugins updates                            # newer versions in the store
manage.py mcms_plugins versions IDENTIFIER
manage.py mcms_plugins rollback IDENTIFIER [--version X.Y.Z]
manage.py mcms_plugins activate|deactivate|remove IDENTIFIER
manage.py mcms_plugins allow-editor IDENTIFIER [--off]
```

## Updates and rollback

Installing another version of an installed plugin (a ZIP upload, `manage.py
mcms_plugins install`, or a store release) **updates** it:

- the new version becomes the current one; the plugin stays on or off, and
  "allow editor scripts" is kept;
- if the plugin is on, the new version's dependencies must be on, or the
  update is refused;
- its source and review status are the new version's (a store release is
  reviewed; an uploaded ZIP is not, even over a store plugin);
- the files of the newest **3** versions are kept (`MAX_KEPT_VERSIONS`), older
  ones are removed; every version stays in the history.

**Rollback** makes a kept version current again: on the plugin's admin page
(**Versions**, "Roll back to …"), or `manage.py mcms_plugins rollback
IDENTIFIER [--version X.Y.Z]`. Without a version, it goes back to the newest
kept version before the current one.

The admin's plugin list shows, in **Update**, a newer version in the store
(from the last time the store was read); the store page and the plugin's
page have an **Update** button. `manage.py mcms_plugins updates` asks the
store.

## Templates

The MCMS templates of plugins that are on are offered in the editor's
**Templates** list, next to the built-in ones, with the plugin's name. Their
keys are `<plugin>/<template identifier>` (e.g. `example/example_card`), so
they never clash. A template that cannot be read is left out and logged.

Templates mark the elements their scripts need with the global `plugin`
field (`data-mcms-plugin`) and pass settings for one element in
`plugin_options` (`data-mcms-plugin-options`); see
[Plugin hooks](../API/frontend.md#plugin-hooks).

## Turning on and off

A new plugin is off. In the admin (**MCMS Plugins › Plugins**, superusers
only), tick **Active**:

- A plugin can be turned on only when the plugins it depends on are on
  (bundled ones always are).
- A plugin cannot be turned off or removed while an active plugin depends on
  it.
- **Allow editor scripts:** an unreviewed plugin's editor scripts and styles
  load only when a superuser allows them, because they run with the admin's
  session. Reviewed (store) and bundled plugins' editor assets always load.

Removing a plugin in the admin deletes its record and all its files. It is
refused (before the confirmation page) while a plugin that is on needs it.

## Assets

Scripts and styles are served by `mcms.plugins.views.plugin_asset` at
`/_mcms/plugins/<identifier>/<version>/<path>?v=<checksum>`, straight from the
plugin's folder; nothing is copied into static folders, and no
`collectstatic` is needed. Only declared scripts and styles of plugins that
are on are served (editor ones only when allowed), never through a link. The
responses can be cached for a year (`immutable`): the URL changes with the
version and the files' checksum.

The URL is in `mcms.urls`, so include it (last) in your URLconf.

- Public pages: the plugins' styles go in `<head>` (before the theme CSS, so
  the theme wins) through the `styles` variable of `mcms/page.html`; scripts
  go at the end of `<body>`, deferred, through `scripts`. If you override
  `mcms/page.html`, keep both.
- Editor: editor styles in `<head>`; editor scripts after the editor's own
  modules (deferred), with `window.MCMS_EDITOR`, `window.ObjectEditor` and
  `window.MCMSEventConsole` available.

Scripts load in dependency order: a plugin's scripts come after those of the
plugins it depends on.

## API

```python
from django.apps import apps

manager = apps.get_app_config("mcms_plugins").plugin_manager
manager.install(path)  # a ZIP or a folder; returns a PluginRecord
manager.store_index()  # the store's StoreIndex (cached)
manager.install_from_store("example")  # reviewed; latest version (or an update)
manager.available_updates()  # {identifier: newer store version}
manager.versions("example")  # history, newest first
manager.rollback("example")  # back to the previous kept version
manager.templates()  # {"example/example_card": TemplateDefinition}
manager.activate("example")
manager.set_editor_assets_allowed("example", True)
manager.deactivate("example")
manager.uninstall("example")
manager.enabled()  # plugins that are on, in dependency order
manager.asset_urls("js")  # also "css", "editor_js", "editor_css"
```

Errors are `mcms.plugins.exceptions.PluginError` subclasses with a message
for the user: `PluginInstallationError` (and `PluginPackageError`,
`PluginAlreadyInstalledError`), `PluginDependencyError`,
`PluginNotFoundError`, `PluginsNotConfiguredError`, `PluginStoreError`.

## Development

```bash
uv run pytest tests/plugins
```
