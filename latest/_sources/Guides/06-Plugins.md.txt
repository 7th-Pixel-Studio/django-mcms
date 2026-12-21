# Plugins

Plugins add MCMS templates, scripts and styles, for the public site and the
editor, without code changes or a deployment. They are declarative: a
plugin never contains Python, Django templates or HTML.

Plugins are managed by **superusers** only.

## Where plugins come from

| Source | Trust | How |
| --- | --- | --- |
| **Bundled** | Part of MCMS | Always on: `mcms_form` (sends POST forms in the background and shows the answer; GET forms, such as search, load normally; `data-mcms-form="native"` opts a form out), `mcms_menu` (the menu button and sub-menu buttons of menus), `mcms_motion` (starts element animations set to play when scrolled into view), `mcms_navigation`, `mcms_popup` |
| **Plugin store** | Reviewed by 7th Pixel Studio | **MCMS Plugins › Plugin store** in the admin |
| **ZIP upload** | Not reviewed: at your own risk | **MCMS Plugins › Plugins › Upload ZIP** |

The store lists plugins from the
[mcms-plugin-store](https://github.com/7th-Pixel-Studio/mcms-plugin-store)
repository. Every version there is pinned to a commit and a checksum, and
was reviewed by members of the 7th Pixel Studio organisation before it was
listed. MCMS checks the checksum before installing.

## Before you start

Installed plugins are stored in a folder outside your code:

```python
MCMS_PLUGINS_ROOT = "/var/lib/mysite/plugins"
```

It must be writable by the web server and the same for every server
process. Without it, only bundled plugins work. `python manage.py check`
tells you if it is missing or unusable.

## Installing, turning on, updating

1. Install from the store page (or upload a ZIP). A new plugin is **off**.
2. Tick **Active** on the plugin. Plugins it depends on must be on first.
3. When the store has a newer version, the plugin list shows it under
   **Update**, and the store page and the plugin's page offer an **Update**
   button. MCMS keeps the files of the three most recent versions; on the
   plugin's page, **Versions** › **Roll back to …** returns to one of them.

An unreviewed (uploaded) plugin's **editor** scripts and styles load only
after a superuser ticks **Allow editor scripts**, because they run with the
admin's session. Its public scripts load once it is on.

From the command line:

```bash
python manage.py mcms_plugins store                 # what the store offers
python manage.py mcms_plugins install-store example --activate
python manage.py mcms_plugins updates
python manage.py mcms_plugins rollback example
python manage.py mcms_plugins list
```

All sub-commands: [API: commands](../API/commands.md#mcms_plugins).

## What a plugin can do

- **Templates** appear in the editor's Templates list as
  `<plugin>/<template>`.
- **Scripts and styles** for the public site are added to every page
  (styles before the theme, so the theme wins; scripts deferred at the end).
- **Editor scripts and styles** extend the editor (for example the popup
  plugin's editing aid). They can read `window.MCMS_EDITOR`.
- **Settings** a superuser sets for each site in **MCMS Plugins › Plugin
  settings**: a message, a colour, an ID. See [Settings](#settings).

## Settings

When a plugin has settings, a superuser sets them for each site: **MCMS
Plugins › Plugin settings › Add**, choose the site and the plugin, save, and
the plugin's settings appear. Leave a value empty to use the plugin's
default. Changes show on the site at once.

Settings are visible to every visitor (they are part of the page). Never
enter a password or private key; a plugin that needs one cannot be a
plugin (MCMS plugins never run code on the server).
## Writing a plugin

A plugin is a folder with a `plugin.json`:

```text
price_cards/
├── plugin.json
├── templates/price_cards.json
├── css/price_cards.css
├── js/price_cards.js
└── README.md
```

```json
{
  "identifier": "price_cards",
  "name": "Price cards",
  "version": "1.0.0",
  "author": "Your name",
  "description": "Three pricing cards with a highlighted middle one.",
  "templates": ["price_cards.json"],
  "css": ["price_cards.css"],
  "js": ["price_cards.js"],
  "editor_js": [],
  "editor_css": [],
  "dependencies": [],
  "requires_mcms": ">=0.3.0"
}
```

`requires_mcms` says which MCMS versions the plugin works with; sites
running another version refuse it with a message saying so. Set it to the
version that added the newest feature you use.

Templates are MCMS template JSON (the format is in
[mcms.templates](../Packages/templates.md#json)). The easiest way to make
one is to build the section in the editor and copy it (Ctrl+C): the copied
branch is kept in the browser's local storage under
`mcms-editor-clipboard`, in the tree format a template's `tree` needs.

Check a package before you share it; this prints its checksum:

```bash
python manage.py mcms_plugins check price_cards/
```

You can check the plugin's git clone directly: its `.git` folder is left
out. Other repository files, such as `.gitignore` or `.github/`, are not
allowed beside `plugin.json`; if you need them, put the plugin in a
`plugin/` folder of the repository and check it with `--path plugin`.

The checks refuse, among other things, files that are not declared (so no
Python or HTML), paths and links that lead outside the folder, and
oversized packages.
The full list is in [mcms.plugins](../Packages/plugins.md#checks-when-installing).

### Scripts

Public scripts run on every page of every site while the plugin is on.
Write them to do nothing on pages that do not use them, by looking for
their elements first. Your templates mark those elements with the
**Plugin** field (every element has it; it renders `data-mcms-plugin`), and
can pass text to the script in **Plugin options**
(`data-mcms-plugin-options`):

```js
document.querySelectorAll('[data-mcms-plugin="price_cards"]').forEach((element) => {
  const options = element.dataset.mcmsPluginOptions || "";
  // ...
});
```

Editors can change both fields, so read only the options you understand
and ignore the rest. The hooks need MCMS 0.3.0 or later; details are in
[Plugin hooks](../API/frontend.md#plugin-hooks).

Style your elements through the same attribute
(`[data-mcms-plugin="price_cards"]`), the component classes, or classes of
elements your script creates, and use the theme's custom properties
(`var(--color-accent)`), so the plugin fits every theme.

### Settings

Declare what a site can change under `"settings"` in `plugin.json`, each
with a content field type (`text`, `long_text`, `integer`, `float`,
`boolean`, `choice`, `color`, `url`, `email`, `date`, `time`, `datetime`)
and a default:

```json
"settings": {
  "message": {"type": "long_text", "label": "Message", "default": "We use cookies."},
  "background": {"type": "color", "default": "#111827"}
}
```

Use them in a template's text as `--plugin.price_cards.message--`, in CSS
as `var(--plugin-price-cards-background)` (colours and numbers), and in
scripts:

```js
const { message } = window.MCMS.pluginSettings("price_cards");
```

The full rules are in [mcms.plugins](../Packages/plugins.md#plugin-settings).

### Publishing in the store

Open a pull request in the mcms-plugin-store repository that adds your
plugin's repository, version, commit and checksum to `index.json`. Its
README and REVIEWING.md describe what reviewers look at.
