# Changelog

All notable changes to django-mcms are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.4.0] - 2026-12-22

### Added

- The theme store (M14, ADR-021), in `mcms.themestore`:
  - theme packages: a theme, the layouts, shared sections and pages of its
    starter, templates for the editor, the plugins it needs, and Unsplash
    credits, checked like the store checks them (`check_package`,
    `mcms_theme check-package`);
  - plugins with themes: installing a theme whose plugins are not ready
    lists them, and installs them from the plugin store and turns them on
    when a superuser agrees (`--with-plugins` on the command line);
  - installing reviewed themes from `7th-Pixel-Studio/mcms-theme-store` at
    their pinned commit, or packages from a file; each version is its own
    theme, so updates install beside and sites switch when ready;
  - starters: a theme's layouts, shared sections and pages added to any
    site, never overwriting (taken names and paths get new ones, and pages
    follow renamed sections);
  - the editor offers the templates of a site's store theme
    (`mcms.templates.providers`, for any app to offer site-dependent
    templates);
  - export: a theme, and a site's pages, as a package for the store;
  - admin pages for superusers: **Store themes**, **Theme store** with
    screenshots, previews inside the admin, **Load starter**;
  - `mcms_theme store`, `install-store`, `install-package`,
    `check-package`, `starter`, `export-package`;
  - settings `MCMS_THEME_STORE_URL`, `MCMS_THEME_STORE_PREVIEWS_URL`,
    `MCMS_THEME_STORE_TIMEOUT`, `MCMS_THEME_STORE_CACHE`.
- The store itself, outside this package: `7th-Pixel-Studio/mcms-theme-store`
  (index, checks with MCMS, previews and screenshots built by MCMS and
  published on its GitHub Pages) and `7th-Pixel-Studio/mcms-themes`, the six
  baseline themes as store packages, each with a starter for its kind of
  site (a consultancy, an association, a magazine, a personal site, a
  studio, a software product): five pages, two layouts, shared sections,
  templates, and placeholder pictures in the theme's colours.

### Changed

- `mcms.themestore` is a new app in `MCMS_APPS` (migration
  `mcms_themestore.0001`); the layer of the management commands moves up
  one rank.

## [0.3.1] - 2026-12-22

### Fixed

- Elements with the `hidden` attribute stay hidden in every theme: the
  document base now has `[hidden]:not([hidden="until-found"]) { display:
  none !important; }`. Themes give components a `display` (Stacks,
  Articles), which beat the attribute, so panels, popups and filtered
  elements that scripts hid could stay visible.

## [0.3.0] - 2026-12-22

### Added

- Optional extras: `pip install "django-mcms[images]"` installs Pillow;
  `django-mcms[all]` installs every extra. Without an extra its feature
  falls back and a system check says which extra to install.
- Images: with Pillow, each uploaded JPEG, PNG or WebP image gets smaller
  WebP copies (`MCMS_IMAGE_WIDTHS`, `MCMS_IMAGE_QUALITY`,
  `MCMS_IMAGE_MAX_PIXELS`), and its size is recorded. Pages write `srcset`,
  `sizes`, `width` and `height` for library images, so phones download
  smaller files and pages do not move while images load. `manage.py
  mcms_images rebuild [--missing]` and `mcms_images status`. System check
  `mcms_files.I001` when Pillow is missing.
- Alt text stored with each file: pages use it for an image placed with
  empty alt text, and choosing an image in the editor fills it in.
- Focal point of an image, chosen by clicking it in the library: an image
  cropped with `object-fit: cover` keeps that part in view (`--mcms-focal`
  and `object-position` in the base CSS).
- Folders in the file library and the picker: upload into a folder, filter
  by folder, move a selection to another folder. Migration
  `mcms_files.0002`.
- `mcms.core.models.OrderedJSONField`.
- Shared sections (`mcms.sections`, ADR-019): parts of a page edited once and
  placed on many pages and layouts of a site, with a draft and a published
  version. **MCMS Shared sections** in the admin (state, where each is used;
  a section in use cannot be deleted) and a section editor with
  **Publish**. The new component `shared_section` places one; its field
  offers the site's sections, with **Edit shared section** and **Make it
  part of this page** (editor operation `detach_section`). A section shows
  the visitor's and the address's data, not the page's, and cannot hold
  another (event codes `render.section_missing`, `render.section_nested`).
  Pages' search text includes their sections' text. New app
  `mcms.sections.apps.MCMSSectionsConfig` in `MCMS_APPS` (migration
  `mcms_sections.0001`).
- Menus (`mcms.menus`, ADR-020): each site's lists of links to its pages or
  to addresses, three levels deep, edited in **MCMS Menus** with a links
  editor (move, nest, remove; addresses checked). Page links follow their
  page's path and title; links to pages that are not published, or that the
  visitor may not see, are left out. The new component `menu` shows one,
  with the current page marked (`aria-current="page"`); its field offers
  the site's menus and **Edit menu**. Every theme's CSS lays menus out as a
  column on narrow screens and a row with drop-downs from its `md`
  breakpoint, from the theme's tokens; on narrow screens the open menu is
  a panel over the page, below its button, so the header does not move.
  The new bundled plugin `mcms_menu` adds the menu button and sub-menu
  buttons and closes the menu when a link is chosen (keyboard and
  screen-reader friendly; without JavaScript every link stays
  reachable). Event code
  `render.menu_missing`. New app `mcms.menus.apps.MCMSMenusConfig` in
  `MCMS_APPS` (migration `mcms_menus.0001`).
- Plugin settings (M13a): plugins declare `"settings"` in `plugin.json`,
  each an MCMS content field (`text`, `long_text`, `integer`, `float`,
  `boolean`, `choice`, `color`, `url`, `email`, `date`, `time`,
  `datetime`) with a default, checked with the manifest; names that look
  like secrets are refused (settings are public). Superusers set values per
  site in **MCMS Plugins › Plugin settings** (migration
  `mcms_plugins.0004`). Pages get them as `--plugin.<plugin>.<setting>--`,
  through `window.MCMS.pluginSettings()` (`static/mcms/plugin_settings.js`)
  and as CSS custom properties for colours and numbers.
- `mcms.content.fields.ColorField` (`color`).
- Plugin hooks (M13b): every element has the optional fields `plugin` and
  `plugin_options`, rendered as `data-mcms-plugin` and
  `data-mcms-plugin-options`, so plugin templates can mark the elements
  their scripts look for and pass them options.
- `"requires_mcms"` in `plugin.json` (`">=0.3.0"`, `">=0.3.0, <2.0.0"`):
  a plugin that needs another MCMS version is refused when checked or
  installed, with a message naming both versions, and an active one is
  left out of pages and logged (`mcms.plugins.requirements`). Store
  releases may list it too: the store installs and offers as an update
  only the newest release the site's MCMS meets, and shows **Needs MCMS …**
  for the others, refusing them before downloading.
- CI runs the tests once without the optional extras.

### Changed

- `Renderer.render()` takes `menus` (a `MenuLookup`), and
  `MCMSRuntime.menus_for(site_id)`. Every theme's CSS has the menu rules.
- `Renderer.render()` takes `sections` (a `SectionLookup`);
  `PageRepository.publish()` and `mcms.pages.search.extract_text()` take
  `sections` too, to include their text. `MCMSRuntime.sections_for(site_id)`.
- The "MCMS Editors" group also gets the shared sections' and menus'
  permissions (on the next `migrate`).
- `StorePlugin.latest` is the newest release the running MCMS meets (the
  newest of all when none does). `MCMSPlugin` and `StoreRelease` have
  `requires_mcms`.
- Every component has the fields `plugin` and `plugin_options`, so
  `Component.fields` and serialized component definitions list them.

### Fixed

- A plugin's git clone can be checked and installed as it is: version-control
  data (`.git`, `.hg`, `.svn`) is left out of checks, checksums and
  installs, in folders and ZIPs, instead of being refused as undeclared
  files.
- When a package has no `plugin.json` at its top but one of its folders
  does (a plugin in `plugin/` of its repository), the error names that
  folder and the `--path` to use.
- On Postgres, themes, page and layout trees, and form submissions kept
  their JSON in the order Postgres sorts keys, not their own; a theme's
  styles could then compile to CSS rules in another order than on SQLite
  (O7). They now keep their order on every database (migrations
  `mcms_design.0002`, `mcms_layouts.0002`, `mcms_pages.0005`, no change to
  the tables). Themes stored on Postgres before keep their old order until
  imported again from their file (see *Deploying*, Upgrading).

## [0.2.0] - 2026-12-21

### Added

- Element animations: every element can play one of its theme's animations
  when it is scrolled into view, when the page loads, or in a loop, with its
  own duration and delay (**Animation** in the editor's properties; the
  `motion`, `motion_trigger`, `motion_duration` and `motion_delay` fields).
  The bundled `mcms_motion` plugin starts animations as elements come into
  view; without JavaScript they play on load.
- Effects: named, reusable styles in themes (`"effects"`), compiled to
  `.effect-<name>`, switched on per element (**Effects** in the editor) or
  per theme style (`"effects": ["glass"]`, merged under the style).
- Theme editor: **Animations** and **Effects** in the tree, a keyframe
  editor, **Add**/**Delete**, **Play on the sample page**; the sample page
  shows every animation and effect. Theme operations `animation`,
  `animation_add`, `animation_delete`, `effect`, `effect_add`,
  `effect_delete`.
- Starter animations (`rise-in`, `zoom-in`, `blur-in`, `slide-in-left`,
  `slide-in-right`) and effects (`lift`, `glow`, `grow`, `raised`, `glass`)
  in the default and baseline themes; optional tokens
  `motion.duration-entrance`, `motion.easing-entrance`, `motion.distance`
  and `shadow.md` (`mcms.design.roles.OPTIONAL_TOKENS`).
- Variants: section `hero`, cluster `center` and `spread`, paragraph `lead`
  and `muted`.
- Event code `render.motion_ignored`.
- `scripts/build_baseline_bundles.py` generates the baseline bundles.
- Theme export and import: **Export** on each theme in the admin and in the
  theme editor (the working copy, unsaved changes included), **Import
  theme** in the admin (checked first; a taken identifier asks to replace
  the theme or import a copy), `mcms_theme export` and `mcms_theme import`
  (`--replace`, `--as-copy`), and `mcms.design.transfer`. Needs the add and
  change permissions on themes.

- Access rules and the viewer (ADR-018): who may see a page (admin: **Who
  can see this page**; guests are sent to sign in, to another page, or get
  a 404; signed-in visitors without access get a 403 "No access" page), an
  element (**Access** in the editor, the `access*` fields), or a data source
  (`access`, `for_viewer`, and `field_access` for single fields). Audiences: everyone, guests, signed-in
  visitors, staff, members of groups, or a condition on a viewer field.
  `MCMS_VIEWER_CONTEXT` adds a project's fields to the viewer;
  `--viewer.<field>--` in expressions. **Preview as** in the page editor.
  Event code `render.access_invalid`. Migration
  `mcms_pages.0004_pagemodel_access`.
- The demo has a sign-in page for visitors (`/accounts/login/`).
- Documentation site, <https://7th-pixel-studio.github.io/django-mcms/>:
  the Markdown in `docs/` built with Sphinx and published on GitHub Pages,
  one copy per release plus `dev/`, with a version menu and search
  (`docs/conf.py`, `.github/workflows/docs.yml`, `scripts/publish_docs.py`;
  build it with `uv sync --group docs`).
- *How MCMS works*: nine diagrams of the layers, a page request, rendering,
  data contexts, editing, themes, plugin installs, forms and seeds.
- `scripts/check.py` has a `docs` check, skipped until the docs tools are
  installed.

### Changed

- The package's Documentation link points at the documentation site.
- Pages that depend on the visitor are sent with `Cache-Control: private`
  and `Vary: Cookie`; pages with a rule are left out of the sitemap and
  search, and members-only text is not stored for search.
- `Renderer.render()` takes `viewer` (a guest when omitted) and `report`;
  `MCMSRuntime.render_page()` takes `viewer` and `report`.
- `mcms_theme check` on a stored theme now checks its effects too.
- Reduced motion: every theme's CSS makes animations and transitions finish
  at once for visitors who ask for reduced motion.
- Every theme's CSS starts with a document base (`box-sizing`, no body
  margin, heading sizes by level from the `font.size-*` tokens, pictures that
  fit) and its `body` style also applies to `<body>`.
- The default theme's layout styles were overhauled: containers stack their
  content with even gaps, `main` no longer becomes a row on wide screens, the
  header is sticky with the navigation on the right, sections no longer pad
  their sides twice, buttons have no stray margins, and text in dark
  (inverse) sections and the footer is readable (links, muted text, borders
  and accent buttons switch colours there). The `fieldset` style is now
  `field_set`, matching the component.
- The six baseline bundles have a new layout and home page (hero, cards,
  two-column section, quote, call to action) using animations and effects;
  their themes are version 1.1.0.

## [0.1.0] - 2026-12-19

### Security

- An element's own style is checked like a theme style when it is saved and
  when it is rendered (property names, no `; { } < > \` or `url()`, known
  states), so it can be written into a `<style>` element safely.

- URL attributes (`href`, `src`, `action`, `formaction`, `poster`, `cite`,
  `data`, `srcset`) no longer render `javascript:`, `vbscript:` or `data:`
  URLs, however they are written and whether they come from an editor or from
  data; `data:image/…` (not SVG) stays allowed where images load. Such
  attributes are left out and reported as `render.attribute_unsafe`.
- The file library's bulk delete now requires the delete permission (a staff
  user allowed only to view files could delete them).
- Data expressions read only keys of records and JSON objects, list positions
  and dataclass fields; database records show only the fields their data source
  allows. Before, any attribute of a model instance (and its related objects)
  could be read by a page.
- Editor pages and operation endpoints now require an editor: an active staff
  user who is a superuser or in the "MCMS Editors" group. Before, anyone with a
  CSRF token could edit and publish pages, layouts and themes.
- The file picker requires an editor. Uploads are checked against an extension
  allow-list and a size limit (`MCMS_FILES_MAX_UPLOAD_SIZE`, default 20 MiB); the
  MIME type comes from the extension, not the browser. HTML, JavaScript and SVG
  are refused (SVG can be allowed with `MCMS_FILES_ALLOW_SVG`).
- Data values and text in page content are HTML-escaped; attribute values are
  always quoted and escaped.
- Data expressions can no longer use names starting with `_`.
- JSON data sources must be `.json` files among the static files.
- The renderer keeps each request's CSRF token separate.
- Publishing: the public site served the newest draft of a page instead of its
  published version, so unpublished edits were visible.
- Plugins can only be managed by superusers.

### Added

- Package metadata for PyPI (maintainer, e-mail, documentation and issue
  links, classifiers, keywords).
- `scripts/smoke_test_wheel.py`: tests the built package in a new
  environment and a new project made with *Getting started*; CI runs it
  (job **Package**), and the release workflow runs it before publishing.
- The release workflow can publish to TestPyPI as a dry run (run by hand);
  a `v*` tag publishes to PyPI. Both use Trusted Publishing.
- Form submissions are e-mailed to the site's **form notification e-mails**
  (Site settings) or `MCMS_FORMS_NOTIFY_EMAILS`, with the visitor as
  Reply-To; a failed e-mail is logged (`form.notification_failed`).
- A limit on form submissions per visitor (`MCMS_FORMS_RATE_LIMIT`, default
  5 in 10 minutes; `MCMS_FORMS_CLIENT_IP_HEADER` behind a proxy); over it,
  status 429 and `form.rate_limited`.
- The **Form submissions** admin list shows the submitted fields; a
  submission's page shows them in a table.
- Plugin scripts can stop a submission by cancelling `mcms:form:submit`
  (documented as the way plugins hook into forms).
- Templates **Search Box** (a GET form to `/search/`) and **Search
  Results** (a Search data context listing the pages found).
- A search in the properties panels of the page and theme editors: it
  filters properties by name (token names, style properties, component
  fields), never their values; the page editor's Data Context box always
  stays. The theme editor lists tokens and style properties alphabetically.
- The theme editor's **Preview on** list: the sample page (every component,
  in every variant, without a layout; `mcms.editor.theme_sample`) or any page
  of the sites the user may edit. The theme operation `preview` takes a
  `page` and then also returns the page's `html`.
- Theme list columns **Active (default)** and **Chosen by sites**.
- The template **Layout Data Content** (kind `layout`, offered only in the
  layout editor): where pages go in a layout. `TemplateKind.LAYOUT`,
  `default_layout_tree()`, `require_content_node()`,
  `LayoutContentMissingError`, event codes `render.layout_unusable` and
  `render.query_keys_ignored`, `mcms.data.query.unknown_query_keys()`.
- A 404 page in the site's theme: choose one of the site's pages as the
  **404 page** in Site settings, or MCMS shows a default "Page not found"
  page. It is rendered with status 404 at the requested address;
  `handler404 = "mcms.views.not_found"` uses it for every missing URL.
  New: `SiteSettings.not_found_path`, `MCMSRuntime.not_found_response()`,
  event code `render.not_found_page_unusable`.
- The data context's query editor: buttons for lookup, required, filter,
  order, limit and pagination, each with the right inputs, then **Other
  properties** for anything else.
- Insert data lists the fields of records read through a *Context* source
  and the page's URL parameters (`--url.title--`); a navigation button's
  `data-key` offers the page's pagination keys.
- A search field in the editor's Components tab.
- `PageRepository.has_unpublished_changes()`.
- The page editor's **Style** box is a style editor: **Properties**, **States**
  and **Responsive** open and close, with **+ Add property**, **+ Add state**
  (`:hover`, `:focus-visible`…) and **+ Add breakpoint** (the theme's).
  Property names are suggested as you type.

- `TESTS.md`: manual tests in the browser for the admin, the editors and the
  public site, to run before every release.
- The query editor has a *List* type (entered as JSON), so a data context's
  `filter` and `order` can be set in the editor.

- Documentation: guides (getting started, editing pages, themes, showing
  your data, adding components, plugins, several sites, deploying), an API
  reference (settings, URLs, Python extension points, commands, the page
  template, event and check codes), package pages for the runtime and seed
  bundles, and a new README.
- `tests/test_layers.py` checks that sub-packages import only from lower
  layers, as `docs/Architecture/04-Package-Architecture.md` defines them.

- Plugins: updates and rollback. Installing another version (upload, command
  or store) updates a plugin and keeps it on or off; the newest three versions
  keep their files and the plugin's page can roll back to them. Version history
  in `PluginVersionModel` (migration `mcms_plugins/0003`).
- Plugins: newer store versions are shown in the plugin list, the store page
  and the plugin's page, with an Update button; `manage.py mcms_plugins
  updates`, `versions` and `rollback`.
- Plugins: their MCMS templates are offered in the editor (`<plugin>/<template>`).
- The editor's `templates` list holds `{id, name, plugin}` objects (plain
  identifiers are still accepted by the editor).
- Plugin store: the admin's **Plugin store** page and `manage.py mcms_plugins
  install-store` install reviewed plugins from
  `7th-Pixel-Studio/mcms-plugin-store`: the pinned commit is downloaded from
  GitHub and installed only if its identifier, version and files' digest match
  the index. Settings `MCMS_PLUGIN_STORE_URL`, `MCMS_PLUGIN_STORE_TIMEOUT`,
  `MCMS_PLUGIN_STORE_CACHE`.
- `manage.py mcms_plugins` (list, check, install, store, install-store,
  activate, deactivate, remove, allow-editor); `check` prints a package's
  digest for store listings.
- `PluginInstaller.install` takes `subdirectory` (a plugin in a folder of a
  repository) and `verify`.
- Plugins: `MCMS_PLUGINS_ROOT` (where installed plugins live, outside the
  code) and `MCMS_PLUGINS_MAX_UPLOAD_SIZE`; system checks
  `mcms_plugins.I001`, `E001`, `W001`.
- Plugins: the upload page asks the superuser to accept that uploaded plugins
  are not reviewed; refused packages are explained.
- Plugins: package checks (only declared files, extensions, UTF-8, valid
  templates); ZIPs wrapped in one folder are accepted.
- Plugins: dependencies are enforced; unreviewed plugins' editor scripts and
  styles need a superuser's permission ("Allow editor scripts").
- Plugins: styles are loaded (site `<head>` and editor); `mcms/page.html` has a
  `styles` variable.
- Page and layout editor: edit text on the canvas (double-click, Enter or F2;
  Escape cancels); breadcrumbs above the canvas; an "Insert data…" menu for
  text and link fields that lists the data expressions the node can use; theme
  token suggestions (`var(--…)`) for style values; shortcuts Delete, Escape
  (select parent), Alt+↑/↓ (move), and a shortcuts list (? button or key).
- Choice fields describe their typed `values` for the editor.
- Editor: a save queue sends changes one at a time, in order; a status line
  shows "Unsaved changes", "Saving…", "All changes saved" or why a change was
  not saved; the browser asks before leaving with unsaved changes.
- Editor: undo and redo (buttons and Ctrl/Cmd+Z, Ctrl/Cmd+Shift+Z, Ctrl+Y) in
  the page, layout and theme editors, through the new `restore` tree
  operation and theme `preview` section.
- Page and layout editor: duplicate, copy and paste elements (tree buttons,
  a Paste button, Ctrl/Cmd+D, C, V), also between pages and layouts; new tree
  operations `duplicate` and `paste`. Ctrl/Cmd+S saves.
- The editor state includes `tree` (the stored form) and `created_node`; a
  node just added is selected.
- `RenderTree.subtree()`; `RenderTree.insert_tree()` takes an `index`.
- Six baseline themes as built-in seed bundles: `baseline-business`,
  `baseline-editorial`, `baseline-portfolio`, `baseline-product`,
  `baseline-community` and `baseline-minimal`, each with a sample layout and
  home page. Text, links and buttons meet WCAG AA contrast.
- Length units `%`, `ch`, `ex`, `dvw`, `dvh`, `svh`, `lvh`, container units and
  `fr`.
- Component variants: components declare `variants`; the editor offers them and
  the element gets the class `<component>--<variant>` (e.g. `button--ghost`).
  Built-in variants for button, link, section, article, container, alert,
  toast and badge, styled in the default and demo themes.
- "Do not translate" on every component (`no_translate` → `translate="no"`).
- Theme checker (`mcms.design.checker`) and `manage.py mcms_theme check`;
  importing a theme with errors is refused (`ThemeCheckError`).
- `clamp()` lengths in themes; keyframe animations are compiled.
- Site search: published pages' text is stored for search; a `Search` data
  context lists results (PostgreSQL full-text, or word matching elsewhere);
  `manage.py mcms_reindex`. URL query parameters are readable as `--query.q--`.
- Form handlers: forms post to `/forms/<handler>/`; the built-in `store`
  handler saves submissions (admin: Form submissions); register your own with
  `mcms.pages.forms.form_handlers`. Honeypot field and size limits included.
  Migration `mcms_pages.0003`.
- Public pages: include `mcms.urls` last. Every published page is served as a
  complete HTML document (`mcms/page.html`, overridable) with `<html lang>`,
  `<title>` (`MCMS_PAGE_TITLE`), meta description, canonical link and, for
  "noindex" pages, a robots meta tag. Also `/sitemap.xml` and `/robots.txt`.
- Page paths with parameters (`/blog/<slug>/`, `/shop/<int:id>/`), read as
  `--url.slug--`. A data context with `"required": true` makes the page a 404
  when it finds nothing.
- Pages have `description`, `language` and `noindex` fields (migration
  `mcms_pages.0002`).
- Redirects (admin, per site). Changing a page's path redirects the old path.
- Data sources with field allow-lists: `data_registry.register(name, Model,
  fields=[...], lookup_fields=[...], queryset=..., ordering=[...], max_limit=...)`.
- Data context queries: `filter`, `order`, `limit`, `pagination` and `lookup`
  (one record, for detail pages); values may be data expressions. They work on
  database sources, JSON files and data from a parent.
- Rendering keeps going when a component fails: the component is left out on
  the public site, shown as a selectable placeholder in the editor, and reported
  as an event with an error id (`RenderMode`, `mcms.core.event_codes`).
- `MCMSRuntime.page_response()`: a page that cannot be rendered gets a plain 500
  page with the error id (Django's debug page when `DEBUG` is on).
- Editor endpoints share one contract (`mcms.editor.endpoints.editor_endpoint`):
  JSON envelope with `ok`, `error`, `code`, `error_id` and `events`; 400, 404,
  405 and 422 for bad requests; 500 with an error id for anything unexpected.
  Tracebacks only for superusers or with `DEBUG`.
- Events carry the node, component and field, and are logged to `mcms.events`.

- Several sites from one installation (`mcms.sites`, ADR-017). Requires
  `django.contrib.sites`. Pages and layouts belong to a site; themes, plugins and
  media are shared. Site settings choose each site's theme and editors.
- Editors are limited to the sites they are assigned to, in the admin and the editor.
- Seed bundles and `manage.py mcms_seed list|load [--site] [--activate-theme]`.
- Migrations check in `scripts/check.py` and CI.

- `mcms` runtime app with `mcms.runtime.get_runtime()`; `mcms.installed_apps.MCMS_APPS`.
- "MCMS Editors" group, with admin permissions for pages, layouts, themes, files
  and templates, created after `migrate`.
- A bundled default theme, used when no theme is active.
- `scripts/check.py` runs lint, format, type and test checks and writes one report.
- `scripts/new_subpackage.py` creates a new sub-package skeleton.
- GitHub Actions for CI (SQLite and Postgres) and for releases to PyPI.
- `DEVELOPMENT.md` with the milestone tracker, conventions and release steps.

### Changed

- *Getting started* and the README add `handler404 = "mcms.views.not_found"`
  to the project's URLs.
- Ticking **Active** on a theme makes it the only active theme.
- Theme token operations check the value (as the theme checker does) before
  changing the working copy.
- A layout must have a content node: new layouts start with one, and
  `LayoutManager.create_new()`/`update()` and the layout editor refuse a
  layout without one, and a seed bundle with such a layout is a
  `SeedError` naming its file. The editor's Structure labels it **Page content**.
- MCMS's queries ignore keys they do not use instead of failing (they stay
  in the stored query for a project's own resolver).
- Filter and order rows in the query editor use the panel's full width.
- The editor shows **Publish** only when there are unpublished changes.
- Components and templates are listed alphabetically.
- A data context's Source is chosen from a list for *Internal* (the
  registered sources) and *Context* (what the ancestors load) contexts.
- Number fields take a number or a data expression.
- A *required* data context whose query fails makes the page a 404.
- The data mapping given to the editor describes each field as
  `{"type": …, "lookup": …}`.
- Theme and element styles may only use the states in
  `mcms.design.checker.STATES`; a theme with another state no longer passes
  the checker.

- The editor, the file picker and the editor's login redirect find their URLs
  by name, so `mcms.editor.urls` and `mcms.files.urls` may be included under
  any prefix (before, they had to be under `admin/`).
- Architecture documents and ADRs match the code: layers redefined from the
  actual imports; ADR-010 superseded by ADR-014; implementation notes added to
  ADR-004, ADR-005, ADR-009 and ADR-014; ADR-015 marked accepted.

- Every package is fully typed and documented; the typing and docstring
  exceptions for `mcms.content`, `mcms.templates`, `mcms.files` and
  `mcms.layouts` are gone.
- The content app registers every built-in field type (not only text).
- Django model field builders are generic (`DjangoModelFieldBuilder[TextField]`).
- File storages accept anything readable (`Readable`), e.g. Django's uploads.
- `TemplateSerializer.from_json` raises `TemplateValidationError` with a clear
  message, and accepts the tree as a JSON object as well as a string.
- Plugin scripts and styles are served from the plugin's folder at
  `/_mcms/plugins/…` (in `mcms.urls`) instead of being copied into the code's
  static folders. `PluginAssetResolver` and `MCMSRuntime.ensure_plugin_assets`
  are removed; `PluginInstaller.install` returns an `InstalledPackage` and no
  longer writes to the database (`PluginManager.install` does).
- The editors' JavaScript is a set of native ES modules (`core/`, `page/`,
  `theme/`, `widgets/`) with JSDoc types, replacing `page_editor.js`,
  `theme_editor.js` and `object_editor.js`. Plugin editor scripts are loaded
  with `defer` after the editor; `window.MCMS_EDITOR`, `window.ObjectEditor`
  and `window.MCMSEventConsole` remain available to them.
- `scripts/check.py` and CI run the editor's Node tests
  (`tests/editor/js/*.test.mjs`).
- **Themes use 51 shared role tokens** (ADR-008 Amendment 1), e.g.
  `--color-accent`, `--space-md`, `--radius-md`, instead of per-component
  tokens. The default and demo themes were converted; themes made for earlier
  versions must be converted too (they fail the checker).
- Standard breakpoints are mobile-first min-widths that no longer overlap
  (sm 40rem, md 48rem, lg 64rem, xl 80rem, 2xl 96rem); themes' own
  breakpoints are used in the order declared.
- Token names may have segments starting with a digit after the group
  (`space.2xl`).
- Forms with `method` "get" or "dialog" no longer get a CSRF token (it ended
  up in the URL of search forms).
- `MCMSRuntime.render_page()` returns a complete HTML document;
  `configure_page()` is replaced by `page_document()`. `page_response()` follows
  redirects and adds the trailing slash.
- The demo serves pages through `mcms.urls` instead of fixed routes.
- `DataRegistry.register()` requires `fields` for a model; the editor's data
  panel lists only allowed fields.
- Text mixing words and expressions (`"By --post.author--"`) is resolved; a
  missing value in text shows as nothing instead of `None`.
- Removed `DjangoModelDataRetriever` and `JsonModelDataRetriever`
  (see `mcms.data.query` and `mcms.data.retrieval.json.read_json_source`).
- `Renderer.render()` no longer raises for a bad node; pass
  `mode=RenderMode.STRICT` for the old behaviour. `render.validate()` checks
  structure only; node values are checked per node while rendering.
- Editor endpoint responses always include `"ok"`; errors use 4xx/5xx statuses
  (before, most errors were 200 with an error event).

- All migrations were regenerated as `0001_initial` (existing databases must be
  recreated). Page and layout identifiers are unique per site.
- `Registry.unregister()` returns the removed item.
- The demo's `mcms_load_demo` command is replaced by seed bundles in
  `mcms-demo/seeds/`.

- The 12 `mcms-*` distributions are now one distribution, `django-mcms`, with
  sub-packages `mcms.core`, `mcms.content`, … `mcms.editor` (ADR-016). Import paths
  change from `mcms_<name>` to `mcms.<name>`; Django app labels are unchanged.
- Bundled plugins moved to `mcms/plugins/bundled/`.
- Tests moved to `tests/<sub-package>/` and run without the demo application.
- The demo application moved to `mcms-demo/` and uses SQLite by default.

### Fixed

- **MCMS Plugins › Plugins** lists the bundled plugins (always on) above the
  installed ones.
- Installing a plugin checks that its templates' values suit the installed
  components; before, such a template installed and then failed in the
  editor.
- The form spam trap works: every POST form carries it (`mcms_website`,
  off-screen). It was checked but never rendered, and its old name
  (`website`) dropped real "website" fields as spam.
- Search boxes open the results page: the bundled form plugin no longer
  stops GET forms. POST forms sent by it show the handler's message in the
  form (`mcms:form:success`/`error` are now cancelable to replace that).
- The Contact Form template works: it posts name, e-mail and message to
  `/forms/store/` (before: to `#`, with no fields).
- The admin's **Upload files** page shows why files were refused (type,
  size), naming each file; before, nothing was stored and nothing was said.
- Theme editor: after a refused change (a style naming a missing token), the
  corrected value no longer fails with the old error; refused operations
  never enter the working copy, and a new, empty style is kept.
- A half-typed colour in the theme editor no longer makes every later change
  fail with "The theme is not valid"; the colour picker keeps the picked
  colour.
- A page whose layout has no content node (or fails to render around it) is
  shown without the layout instead of an error page.
- Adding a key under the query's **Other properties** no longer empties the
  element's data on the canvas.
- Choosing a data context's Type and then its Source for the first time
  lost the Source ("'' is not registered").
- `/dests/Nowhere/` (a required lookup that fails) answered 200 instead of
  404.
- The canvas of a page per record shows the source's first record instead
  of nothing.
- An element's states (`:hover`) and responsive rules are rendered; before,
  only its properties were, and the rest was silently dropped.

- The page editor's canvas shows the page inside its layout. Choosing a layout
  saves it at once; *None* removes it (it was refused before), and the
  selector shows the page's layout when the editor opens. The layout editor no
  longer shows **Select Layout** and **Publish**.

- Permanent (301) redirects are sent with `Cache-Control: max-age=3600`, so
  browsers stop following a deleted or changed redirect within an hour
  (before, they kept it indefinitely).

- The editors' scripts, styles and ES modules are requested with a version that
  follows their content (`?v=…` and an import map), so browsers no longer run
  cached copies after an upgrade. A cached file picker script requested
  `…/undefined` and showed no files.
- The file picker shows its errors (a refused upload, a failed request)
  instead of only logging them.
- File picker uploads work when the CSRF cookie cannot be read by scripts
  (`CSRF_COOKIE_HTTPONLY`, `CSRF_USE_SESSIONS`).

- On PostgreSQL, site search now requires every word to match, as on other
  databases; before, a page matching only some of the words was found.

- Themes may use a bare `0` for lengths, durations and angles (`"margin": "0"`),
  as CSS and the theme checker allow; the importer refused it, so four seed
  bundles (`blog`, `minimal` in the demo; `baseline-minimal`,
  `baseline-portfolio`) could not be loaded. It is stored as `0px`, `0ms` or
  `0deg`.

- The data context editor kept a query's pagination only until another field
  was edited, replaced the whole query when Key or Per Page changed, and
  showed those fields only after selecting the node again.
- Editing a query in the editor turned its `filter` and `order` lists into
  text.

- A component attribute filled from a field of another name (the form's
  `accept-charset`, from `accept_charset`) dropped the whole element when it
  had a value; its value is now rendered and validated under the field's
  name.

- The "Page Navigation" template could not be added in the editor.
- Selection fields' item limits counted the choices instead of the selected
  values; selection fields with no choices crashed; decimal, URL and slug
  validation crashed on empty values; decimal values that are not finite are
  refused.
- The file picker lists the newest files first.
- Layouts: a clear error when a layout has no content node.
- Removing a plugin that another active plugin needs showed "deleted
  successfully" although nothing was removed; it is now refused before the
  confirmation page.
- Uploaded plugins were installed inside the MCMS package, and the upload was
  written next to the code under the browser's file name; installed plugins
  were not loaded again after a restart.
- A refused plugin upload gave a server error; a second version of an
  installed plugin failed with a database error.
- Page editor: changes to a heading's level, check boxes and other fields
  that are not the text, style or an attribute were not saved; choice values
  were sent as text.
- Page editor: each change reloaded the canvas (losing the scroll position)
  and redrew the Properties panel (losing the focus while typing). The canvas
  is now updated in place.
- Editor requests could overtake each other; theme previews sent together
  could drop a change; saving a theme right after an edit could leave the
  edit out.
- The canvas kept the selection outline only until the next change.
- The page editor did not start: `page_editor.js` had a syntax error.
- Page editor: data context query edits were always rejected; the layout
  returned after an operation was stored under the wrong key.
- Theme editor: editing a colour token raised an error; the "add property"
  dialog crashed when the responsive type was missing; token names such as
  `space.2xl` were refused.
- Lengths, durations and angles were never validated (their check was
  skipped); units given as text are converted and checked.
- Creating a theme in the admin without cloning failed; cloning dropped the
  theme's animations.
- `DesignContext.export()`/`save()` and `DesignManager.import_theme()`/
  `export_theme()` called methods that did not exist.
- Number and integer tokens with text that is not a number gave a
  `ValueError` instead of a serialization error.
- Animations were never compiled; custom breakpoints were ignored and `sm`
  and `md` overlapped (C15–C16). Themes referenced tokens that did not exist
  (`--line-height-body`, `--letter-spacing-body`) and used `rgba()`.
- `Theme ==` another type raised instead of returning `False`.
- Expressions inside text and names without dots were not resolved; text with
  dashes was misread as an expression (C1–C3).
- A data-bound link (`href="--post.url--"`) failed validation (C4).
- Database pagination read the wrong URL parameter, and queries had no order
  (C5–C6). An unknown data context type crashed; a bad page number returned an
  error object (C7–C8).
- Editor operations are validated on a copy and saved only when valid; before,
  a failed operation was still saved.
- Node styles keep `effects`, `animations`, `extends` and breakpoint styles when
  saved, and state styles load as styles. `Style.clone()` keeps `effects`.
- The theme editor can add tokens again.
- Trees created without a root no longer share one root node.

- Every theme created without an explicit id got the same id (`uuid.uuid4()`
  was called once at import instead of per row).
- System checks crashed on an invalid, empty or deprecated MCMS setting (missing
  check ids). `PageSerializer` keeps the layout and site. The page editor opens in
  a fresh process.

- Starting Django no longer writes to the database or loads demo data; demo
  content is loaded with `manage.py mcms_load_demo`.
- Layouts are read from the database when used, so every server process sees
  edits. Missing pages return 404.
- `Page.clone()` keeps the layout; adding a layout or a theme in the admin works;
  layouts no longer share one default tree; repositories raise their documented
  errors; plugin and demo loading no longer hide errors.

- Circular imports in `mcms.design` and `mcms.data` after import sorting. Modules
  inside `mcms` now import names from their defining modules; a test enforces this.
- `RenderTreeSerializer` replaced validation errors with a bare `Exception`, hiding
  which field was wrong. It now raises `InvalidRenderTreeDataError` with the reason.

### Removed

- `mcms.content.adapters` (builders from MCMS fields to Django model fields):
  nothing used them, and ADR-005 argued against them.

- The unused settings `MCMS_SITE_NAME`, `MCMS_ENABLE_CACHE` and
  `MCMS_JSON_INDENT`, and two system checks that did nothing.

- Unused modules: `mcms/files/storage.py` (shadowed by the `storage` package),
  and the empty `settings.py` of the files, layouts and templates apps and
  `files/registry.py`.
- `docs/Roadmap.md` (replaced by the tracker in `DEVELOPMENT.md`),
  `docs/Package-Publishing.md` (replaced by "Releasing" in `DEVELOPMENT.md`),
  `scripts/create-package.bat`, the root `main.py` and `test.css`.
