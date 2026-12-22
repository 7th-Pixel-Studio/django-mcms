# themestore

`mcms.themestore` installs reviewed themes from the 7th Pixel Studio theme
store, with the plugins they need, keeps each installed version as its own
theme, loads a theme's **starter** (its layouts, shared sections and sample
pages) into a site, and offers the theme's **templates** in the editor
([ADR-021](../Architecture/Architecture-Decision-Records/ADR-021-Theme-Store.md)).
Its layer is tools, after `seeds` and before `management`.

| Module | What it holds |
| --- | --- |
| `package` | The package format, reading folders and ZIP archives, `check_package`, the digest |
| `store` | `index.json`: `parse_index`, `StoreTheme`, `StoreRelease`, `ThemeStoreClient` |
| `manager` | `install_from_store`, `install_package`, `plugin_needs`, `provide_plugins`, `available_updates`, `plan_starter`, `load_starter` |
| `editor_templates` | `theme_templates`: the templates of a site's store theme, for the editor |
| `export` | `export_package`: a stored theme, and a site's pages, as a package |
| `models` | `StoreThemeModel`: an installed version, its source and its starter |
| `admin` | **Store themes**, **Theme store**, previews and **Load starter** (superusers) |
| `settings` | `MCMS_THEME_STORE_URL`, `MCMS_THEME_STORE_PREVIEWS_URL`, timeout and cache |

## Theme packages

A package is a folder (a repository, or a folder of one) with a
`manifest.json` in the seed-bundle format plus the store's keys:

```json
{
  "mcms_theme_package": 1,
  "identifier": "business",
  "name": "Business",
  "version": "1.0.0",
  "description": "Clear and trustworthy.",
  "author": "7th Pixel Studio",
  "requires_mcms": ">=0.4.0",
  "theme": "theme.json",
  "layouts": [{"identifier": "main", "name": "Main", "file": "layouts/main.json"}],
  "pages": [
    {"identifier": "home", "title": "Home", "slug": "home", "path": "/",
     "layout": "main", "file": "pages/home.json", "publish": true}
  ],
  "sections": [
    {"identifier": "contact-band", "name": "Contact band",
     "file": "sections/contact-band.json"}
  ],
  "templates": [
    {"identifier": "service-row", "name": "Service with picture", "kind": "section",
     "description": "A picture beside a heading and a list.",
     "file": "templates/service-row.json"}
  ],
  "plugins": [{"identifier": "testimonials", "requires": ">=1.0.0"}],
  "credits": [
    {"image": "https://images.unsplash.com/photo-…",
     "photographer": "Jane Doe",
     "photographer_url": "https://unsplash.com/@janedoe",
     "photo_url": "https://unsplash.com/photos/…"}
  ]
}
```

`check_package` refuses a package unless:

- it holds only the manifest, the files it lists, and `README`, `LICENSE`
  or `CHANGELOG` files (version-control data such as `.git` is left out);
- the theme passes the theme checker and has the package's identifier;
- it has at least one page (its sample, which the store previews);
- layouts have their page-content element, and pages have plain paths
  (`/`, `/about/`; no parameters);
- elements use only MCMS's components, plugin hooks only of the plugins
  bundled with MCMS or listed in `plugins`, and no data contexts;
- pages and layouts place only the package's own shared sections (`sections`);
  a section or a template places none;
- `plugins` names each plugin once, with an optional `requires` (versions,
  as `requires_mcms`); a bundled plugin must meet it already;
- `templates` have a `kind` of `section`, `component` or `page` (at most 40;
  at most 20 sections and 20 plugins);
- pictures are `data:` images or Unsplash images; each Unsplash image has a
  credit, and the page, layout, section or template showing it names the
  photographer and Unsplash ("Photo by Jane Doe on Unsplash").

The digest is the plugin store's: SHA-256 over the sorted paths and the
hashes of the files' contents. A package is also a valid seed bundle.

## Installing

- `install_from_store(identifier, version=None)` reads the index, refuses a
  release for another MCMS before downloading, downloads the pinned commit
  from `codeload.github.com`, checks the package, and installs it only if
  its identifier, version and digest are the reviewed ones.
- `install_package(package)` installs a checked package (a file: not
  reviewed).
- **Plugins.** `plugin_needs(package.plugins)` says, for each plugin, whether
  it is ready, needs turning on, installing or updating from the plugin
  store (the newest release that fits both `requires` and this MCMS), or
  cannot be provided (not listed, no fitting release, the store unreadable,
  or no `MCMS_PLUGINS_ROOT`). Both installs refuse with
  `PluginsNeededError` (its `needs` lists them) unless `with_plugins=True`,
  which installs, updates and turns them on first; a plugin that cannot be
  provided stops the install, and nothing of the theme is installed. The
  admin asks the superuser before installing them.
- **Beside, never over.** The first version gets the store identifier
  (`business`); a later version, or one whose identifier a local theme
  uses, gets the version in its own (`business-1-1-0`, "Business 1.1.0").
  Sites keep their theme until someone chooses another.
- The package's layouts, pages, sections, templates, plugins and credits
  are kept in `StoreThemeModel.package`, so the starter can be loaded later.

## Starters

`plan_starter(install, site_id)` lists what would be added; layouts, shared
sections and pages whose identifiers or paths are taken get new ones
(`main-2`, `contact-band-2`, `/about-2/`; a second `/` becomes `/home/`),
and pages and layouts follow the new names. It also lists the needed plugins
that are not ready (`missing_plugins()`); the starter loads anyway, and
their parts of the pages do nothing until the plugins are on.
`load_starter(install, site_id, use_theme=False, publish=False)` adds them
in one transaction: shared sections are published (only the starter's pages
place them), pages are drafts unless `publish`, and it can make the theme
the site's.

## Templates in the editor

On a site whose theme came from a package, the editor's **Templates** list
also offers the package's templates, shown as from "Business theme" and
keyed `theme:<identifier>/<template>`. They are copied into the page, so
each copy can be changed freely. The theme store registers this with
`mcms.templates.providers.register_template_provider`; other apps can
offer site-dependent templates the same way.

## Previews

The store builds previews with the released MCMS itself (each release
installed in a fresh database, its starter loaded and published, every page
rendered and saved with its scripts and styles):
`<MCMS_THEME_STORE_PREVIEWS_URL>/<theme>/<version>/`
holds `index.html` (the first page), `<page>.html` for each page, and the
screenshots `desktop.png` and `phone.png`. The admin shows them inside a
sandboxed frame (`sandbox="allow-scripts"`, no referrer).
