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
  "dependencies": []
}
```

Templates are MCMS template JSON (the format is in
[mcms.templates](../Packages/templates.md#json)). The easiest way to make
one is to build the section in the editor and copy it (Ctrl+C): the copied
branch is kept in the browser's local storage under
`mcms-editor-clipboard`, in the tree format a template's `tree` needs.

Check a package before you share it; this prints its checksum:

```bash
python manage.py mcms_plugins check price_cards/
```

The checks refuse, among other things, files that are not declared (so no
Python or HTML), paths and links that lead outside the folder, and
oversized packages.
The full list is in [mcms.plugins](../Packages/plugins.md#checks-when-installing).

### Scripts

Public scripts run on every page of every site while the plugin is on.
Write them to do nothing on pages that do not use them, for example by
looking for their elements first:

```js
document.querySelectorAll(".price-cards").forEach((element) => {
  // ...
});
```

Keep styles to your own class names and use the theme's custom properties
(`var(--color-accent)`), so the plugin fits every theme.

### Publishing in the store

Open a pull request in the mcms-plugin-store repository that adds your
plugin's repository, version, commit and checksum to `index.json`. Its
README and REVIEWING.md describe what reviewers look at.
