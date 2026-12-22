# Developing django-mcms

This is the starting point for anyone working on django-mcms. It explains how to
set up, how the code is organised, the conventions every change follows, and where
the project stands. The **milestone tracker** below is the record of progress and is
updated at the end of every milestone.

django-mcms is 7th Pixel Studio's website CMS, built on Django. Developers still
write models, migrations and custom code; MCMS makes page design, theming and data
binding possible without code. It is published as one distribution, `django-mcms`,
whose code lives in the `mcms` package.

---

## Contents

1. [Quick start](#quick-start)
2. [Repository map](#repository-map)
3. [Sub-packages](#sub-packages)
4. [How work is organised](#how-work-is-organised)
5. [Milestone tracker](#milestone-tracker)
6. [Decision log](#decision-log)
7. [Known issues](#known-issues)
8. [Conventions](#conventions)
9. [Checks and CI](#checks-and-ci)
10. [Migrations](#migrations)
11. [Releasing](#releasing)
12. [Adding a sub-package](#adding-a-sub-package)

---

## Quick start

You need Python 3.13 or newer and [uv](https://docs.astral.sh/uv/). Node.js 22 is
optional; it is only used for the editor's JavaScript tests.

```bash
git clone https://github.com/7th-Pixel-Studio/django-mcms.git
cd django-mcms
uv sync --all-packages --all-extras     # creates .venv and installs everything
uv run python scripts/check.py          # lint, format, types and tests
```

Run the demo site (SQLite, no database setup needed):

```bash
cd mcms-demo
uv run python manage.py migrate
uv run python manage.py createsuperuser
uv run python manage.py mcms_seed list      # optional: demo content as seed bundles
uv run python manage.py mcms_seed load demo --activate-theme
uv run python manage.py runserver
```

Then open <http://localhost:8000/admin/> and, for each bundle you loaded,
<http://localhost:8000/demo/>, `/minimal/`, `/blog/` or `/tech/`.

Nothing is loaded automatically: starting the site never writes to the database.
Loading a bundle again is safe; it skips what already exists.

**Sites.** The demo runs one site (`SITE_ID = 1`). To serve several sites from
one installation, remove `SITE_ID`, add a Site per domain in the admin, and give
each one Site settings (its theme and editors). See ADR-017.

**Editors.** Superusers can use everything. Anyone else who should edit content
needs to be staff, a member of the "MCMS Editors" group (created by `migrate`),
and listed as an editor in the Site settings of each site they work on. Themes
and media are shared, so any editor can change them. Plugins and Site settings
are managed by superusers only.

**Demo settings.** The demo runs in debug mode with a throwaway secret key unless
you set `MCMS_DEMO_DEBUG=false`, `MCMS_DEMO_SECRET_KEY` and
`MCMS_DEMO_ALLOWED_HOSTS` (for example in `mcms-demo/.env`).

To try the demo on Postgres instead, set `MCMS_DEMO_DATABASE=postgres` and the
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (and optionally `POSTGRES_HOST`,
`POSTGRES_PORT`) environment variables, for example in `mcms-demo/.env`.

---

## Repository map

```text
src/mcms/        the django-mcms distribution; one sub-package per capability
tests/           tests, one folder per sub-package; tests/settings.py for the suite
mcms-demo/       demo application (never published)
docs/            guides, API reference, sub-package pages, architecture and ADRs;
                 conf.py builds them into the documentation site (Sphinx)
scripts/         check.py (run all checks), new_subpackage.py, publish_docs.py
TESTS.md         manual tests in the browser, run before every release
.github/         CI, release and documentation workflows
```

The full layout and its rules are in
[docs/Architecture/03-Repository-Structure.md](docs/Architecture/03-Repository-Structure.md).

---

## Sub-packages

Each sub-package is a Django app, labelled `mcms_<name>`. A sub-package imports only
from lower layers; `tests/test_layers.py` enforces it.

| Sub-package | Layer | Responsible for | Docs |
| --- | --- | --- | --- |
| `mcms.core` | Foundation | Registries, settings, events, permissions, the exception hierarchy | [core](docs/Packages/core.md) |
| `mcms.content` | Building blocks | Field types: validation and editor widgets | [content](docs/Packages/content.md) |
| `mcms.data` | Building blocks | Data sources, data contexts, `--expression--` binding | [data](docs/Packages/data.md) |
| `mcms.design` | Building blocks | Themes, design tokens, styles, CSS compiler | [design](docs/Packages/design.md) |
| `mcms.sites` | Building blocks | Sites, per-site theme and editors | [sites](docs/Packages/sites.md) |
| `mcms.files` | Building blocks | Media files and storage | [files](docs/Packages/files.md) |
| `mcms.components` | Presentation | The component library (74 components) | [components](docs/Packages/components.md) |
| `mcms.render` | Presentation | The render tree and HTML renderer | [render](docs/Packages/render.md) |
| `mcms.templates` | Features | Reusable section templates | [templates](docs/Packages/templates.md) |
| `mcms.layouts` | Features | Shared page layouts | [layouts](docs/Packages/layouts.md) |
| `mcms.pages` | Features | Pages, versions, publishing, redirects, search, forms | [pages](docs/Packages/pages.md) |
| `mcms.plugins` | Features | Declarative plugins and the bundled plugins | [plugins](docs/Packages/plugins.md) |
| `mcms.sections` | Features | Shared sections: parts of a page edited once, placed on many | [sections](docs/Packages/sections.md) |
| `mcms.menus` | Features | Menus: links to pages and addresses, per site | [menus](docs/Packages/menus.md) |
| `mcms` (runtime) | Runtime | `get_runtime()`, public views and URLs, `MCMS_APPS` | [runtime](docs/Packages/runtime.md) |
| `mcms.editor` | Tools | The visual page, layout and theme editors | [editor](docs/Packages/editor.md) |
| `mcms.seeds` | Tools | Seed bundles and the `mcms_seed` loader | [seeds](docs/Packages/seeds.md) |

The layers are defined in
[docs/Architecture/04-Package-Architecture.md](docs/Architecture/04-Package-Architecture.md).

---

## How work is organised

The project is built in milestones (M0 to M7 were the overhaul up to 0.1.0;
M8 onwards lead to 0.2.0 and 1.0.0). Each milestone:

1. is built on the `dev` branch (made from `main`; the overhaul up to 0.1.0
   used `overhaul`);
2. is delivered as a zip of the changed files, with a note listing what
   changed and any files to delete;
3. is unpacked over the branch (everything except `.git`) and committed, so Git
   shows exactly what changed;
4. is checked by running `uv run python scripts/check.py` and sharing the summary
   (or `check-report.txt` when something fails);
5. is marked done in the tracker below once the checks pass;
6. reaches `main` through a pull request from `dev` (`main` takes no direct
   pushes); releases are tagged on `origin/main` after the merge.

**Local changes.** If you change something yourself between deliveries, share the
changed file or the `git diff` before the next milestone starts, so it is carried
forward rather than overwritten.

---

## Milestone tracker

Status values: Not started · In progress · Delivered (awaiting checks) · Done.

| # | Milestone | Status |
| --- | --- | --- |
| M0 | Restructure into one `mcms` package, tooling, check script, CI, this file | Done (16 Dec 2026) |
| M1a | Security fixes, the `mcms` runtime, no start-up side effects, smaller M1 bugs | Done (16 Dec 2026) |
| M1b | Sites and per-site editors, seed bundles, migration reset, typing of core and pages | Done (16 Dec 2026) |
| M2 | Renderer error handling, events per request, editor endpoint wrapper | Done |
| M3a | Data sources with field allow-lists, query schema, expression fixes, typing of data | Done (16 Dec 2026) |
| M3b | Page paths with parameters, public page route, full HTML documents, titles and meta, redirects, sitemap | Done (17 Dec 2026) |
| M3c | Site search and form handlers | Done (17 Dec 2026) |
| M4a | ADR-008 amendment, 51 role tokens, theme checker and `mcms_theme check`, animations and breakpoints, themes converted | Done (17 Dec 2026) |
| M4b | Component variants, "do not translate", typing of components | Done (17 Dec 2026) |
| M4c | Six baseline themes, typing of design | Done (17 Dec 2026) |
| M5a | Editor JavaScript split into ES modules, JSDoc types, Node tests, editor bug fixes | Done (17 Dec 2026) |
| M5b | Save queue, saving indicator, leave warning, undo/redo, duplicate/copy/paste | Done (17 Dec 2026) |
| M5c | In-place canvas updates, inline text editing, breadcrumbs, data and token pickers, shortcuts | Done (17 Dec 2026) |
| M6a | Plugin format and package checks, files outside the code, ZIP upload, dependencies, serving assets, typing of plugins | Done (17 Dec 2026) |
| M6b | Plugin store and installs from GitHub (pinned commits, reviewed), `mcms_plugins` command | Done (17 Dec 2026) |
| M6c | Updates and rollback, plugin templates in the editor, admin polish | Done (17 Dec 2026, with M7a) |
| M7a | Typing, docstrings and tests of `mcms.content`, `mcms.templates`, `mcms.files`, `mcms.layouts`; ratchets emptied | Done (17 Dec 2026) |
| M7b | Guides, API reference, architecture docs and ADRs current, README | Done (19 Dec 2026): all manual tests (`TESTS.md`) passed after fixes M7b-fix1 to fix17 (fix5 withdrawn); all checks green |
| M7c | Package metadata, release checklist, wheel tested in a clean project, first PyPI release (0.1.0) | Done (19 Dec 2026): **django-mcms 0.1.0 released on PyPI** |
| M8 | Animations and effects: see [M8](#m8-animations-and-effects) | Done (21 Dec 2026) |
| M9 | Theme export and import (admin and commands): see [M9](#m9-theme-export-and-import) | Done (21 Dec 2026) |
| M10 | Viewer context and access rules: see [M10](#m10-viewer-context-and-access-rules) | Done (21 Dec 2026) |
| M11 | Versioned documentation site on GitHub Pages, with diagrams; **release 0.2.0**: see [M11](#m11-documentation-site-and-release-020) | Done (21 Dec 2026): **django-mcms 0.2.0 released** |
| M12a | Theme order kept on every database (O7); media: alt text, focal point, folders, image sizes and `srcset` (Pillow optional): see [M12](#m12-content-essentials) | Done (21 Dec 2026) |
| M12b | Shared sections (`mcms.sections`, ADR-019): see [M12](#m12-content-essentials) | Done (21 Dec 2026) |
| M12c | Menus, responsive (`mcms.menus`, ADR-020): see [M12](#m12-content-essentials) | Done (21 Dec 2026) |
| M13a | Plugin settings (content fields, per site, superusers; public): see [M13](#m13-plugin-settings-and-common-plugins) | Done (21 Dec 2026) |
| M13b | Plugin hooks and eleven common plugins, in their own repositories: see [M13](#m13-plugin-settings-and-common-plugins) | Done in code (batches 1 to 3, charts, back-to-top 1.2.0; **0.3.0** and **0.3.1 released** 22 Dec 2026; awaiting the store listing) |
| M14a | Theme store in MCMS: packages, install beside, starters, export, admin and previews: see [M14](#m14-theme-store) | Done (22 Dec 2026) |
| M14b | The theme store repository, previews, the six themes; release 0.4.0: see [M14](#m14-theme-store) | Delivered; reworked by M14c |
| M14c | Theme starters per kind of site, shared sections, editor templates, plugins installed with themes: see [M14](#m14-theme-store) | Delivered: **0.4.0** prepared (awaiting checks); then the store listings (`TESTS.md` sections 24, 25) |
| M15 | Caching of the static parts of pages: see [M15](#m15-caching) | Not started (toward 1.0.0) |
| M16 | API freeze and release 1.0.0: see [M16](#m16-release-100) | Not started (1.0.0) |

**Releases.** 0.2.0 is released at the end of M11 and holds M8 to M11.
0.3.0 holds M12, M13a and the MCMS part of M13b (plugin hooks,
`requires_mcms`); the M13b plugins need it. 0.3.1 keeps hidden elements
hidden in every theme. 0.4.0 holds the theme store (M14). 1.0.0 is released at the end
of M16. Other releases in between are optional and decided at the time. Work that is not planned is
listed under [Possible future projects](#possible-future-projects).

### M0: Restructure and tooling

- [x] One distribution, `django-mcms`, with code in `src/mcms/<sub-package>/`
- [x] Imports rewritten (`mcms_pages` → `mcms.pages`); app labels unchanged
- [x] Bundled plugins moved to `src/mcms/plugins/bundled/`
- [x] Tests moved to `tests/<sub-package>/`, running on `tests/settings.py` (SQLite, no demo)
- [x] Demo moved to `mcms-demo/` (`mcms_demo` module), on SQLite by default
- [x] `pyproject.toml`: hatchling build, ruff, mypy (strict, with a ratchet), pytest, coverage
- [x] `scripts/check.py` and `scripts/new_subpackage.py` (replaces `create-package.bat`)
- [x] GitHub Actions: CI (lint, types, tests on SQLite and Postgres, build) and release
- [x] ADR-016 (single distribution); ADR-001/002 superseded, ADR-003 amended
- [x] Repository Structure and Package Architecture docs updated; Roadmap replaced by this file
- [x] Checks pass on your machine (16 Dec 2026: lint, format, types, 1,088 tests)

### M1a: Security and runtime

- [x] S1: editor pages and endpoints for editors only (`mcms.core.permissions`)
- [x] S2: file picker for editors only; uploads checked by extension allow-list and size; SVG off by default
- [x] S3: data values and text escaped in content
- [x] S4: attribute values always quoted and escaped exactly once; failures leave the attribute out
- [x] S5: expressions cannot use names starting with `_`
- [x] S6: JSON data sources limited to `.json` static files
- [x] S7: CSRF token held per render call, not on the shared renderer
- [x] S8 (found in M1a): published page lookup returned the latest draft
- [x] "MCMS Editors" group and its admin permissions created after `migrate`; plugin admin superuser-only
- [x] `mcms` is the runtime app: `mcms.runtime.get_runtime()`, `mcms.installed_apps.MCMS_APPS`
- [x] Creating the runtime reads and writes nothing; plugin assets prepared on first use
- [x] Layouts read from the database on each use (P2); missing pages give a 404
- [x] Bundled default theme (`mcms/design/themes/default-theme.json`) used when none is active
- [x] Demo: label `mcms_demo`, explicit `mcms_load_demo`, secrets from the environment, `demotest` removed
- [x] Fixed C11, C12, C13, C17, C18, R7, R8, P6, P7, O1, O2
- [x] Tests for every change (94 new tests)
- [x] Checks pass on your machine (16 Dec 2026: 1,181 tests; one mypy fix in M1a-fix1)

### M1b: Sites, seeds and migrations

- [x] `mcms.sites`: Django sites framework required; `SiteSettings` (theme, editors); ADR-017
- [x] Pages and layouts belong to a site; identifiers and paths unique per site
- [x] Public pages served from the request's site; per-site theme with fallbacks
- [x] Editors assigned per site; admin and editor limited to assigned sites; theme preview limited too
- [x] Seed bundles (`mcms.seeds`) and `mcms_seed list|load [--site] [--activate-theme]`
- [x] Demo content converted to four bundles in `mcms-demo/seeds/`; `mcms_load_demo` removed
- [x] `scripts/reset_migrations.py`; migrations check in `check.py` and CI
- [x] `mcms.core` and `mcms.pages` fully typed and documented; off both ratchets
- [x] Docstring rule (ruff `D1`) enforced for finished packages
- [x] Fixed C19 (missing check ids), C20 (page editor failed to open in a fresh process), C21 (serializer dropped layout)
- [x] Tests for every change
- [x] Migrations generated on your machine, checks pass (16 Dec 2026: 1,226 tests; types and theme-id fixes in M1b-fix1)

### M2: Rendering that keeps going

- [x] Error boundary per node; visible placeholder in the editor, empty on the public site (`RenderMode`)
- [x] Validation collects problems instead of stopping the page (values checked per node)
- [x] One event collector per request; events carry node, component, field and an error id, and are logged
- [x] Event code catalogue (`mcms.core.event_codes.EventCode`)
- [x] `runtime.page_response()`: 404, or a plain 500 page with the error id
- [x] `@editor_endpoint` wrapper: permission check, POST only, JSON parsing, one JSON envelope, 4xx/5xx codes
- [x] Validate operations on a copy before saving (`mcms.editor.operations`)
- [x] `mcms.render` and `mcms.editor` (Python) fully typed, documented and tested
- [x] Checks pass on your machine (16 Dec 2026: all checks, 1,327 tests)

### M3: Data and website basics

M3 is delivered in three parts, like M1: M3a (data), M3b (public pages) and
M3c (search and forms).

- [x] M3a: Data source registry with field allow-lists (`DataSource`, `Record`)
- [x] M3a: Query schema: filter, order, limit, pagination, single-record lookup (`mcms.data.query`)
- [x] M3a: Expression fixes C1–C8; expressions read only mappings, list positions and dataclass fields (S5)
- [x] M3a: `mcms.data` fully typed, documented and tested
- [x] M3a: Checks pass on your machine (16 Dec 2026)
- [x] M3b: Page paths with parameters (`/blog/<slug>/`) and `--url.slug--`; `"required": true` queries answer 404
- [x] M3b: Public page route (`mcms.urls`; 404 when missing; trailing-slash redirect), full HTML documents, `<html lang>`
- [x] M3b: Page titles (`MCMS_PAGE_TITLE`), meta descriptions, noindex; redirects (automatic on path change); sitemap and robots.txt
- [x] M3b: Checks pass on your machine (17 Dec 2026)
- [x] M3c: Site search (Postgres full-text when available; `Search` data context; `mcms_reindex`)
- [x] M3c: Form handler registry (`/forms/<handler>/`, built-in `store`, honeypot, limits)
- [x] M3c: Checks pass on your machine (17 Dec 2026)
- [x] M3b: Public-page parts of `mcms.pages` tested (typing done in M1b)

### M4: Design system

M4 is delivered in three parts: M4a (tokens and checking), M4b (components)
and M4c (baseline themes).

- [x] M4a: ADR-008 amended: shared role tokens, `clamp()` allowed, eight-digit hex for transparency
- [x] M4a: 51 role tokens (`mcms.design.roles`; the agreed 48 plus `color.info`, `size.control-height`, `size.icon`); default and demo themes converted
- [x] M4a: Theme validation enforced on import; `mcms_theme check` command
- [x] M4a: Animations compiled; custom breakpoints; standard breakpoints no longer overlap
- [x] M4a: Checks pass on your machine (17 Dec 2026)
- [x] M4b: Component variants (`ComponentMetadata.variants`, class `<component>--<variant>`, styles in the default and demo themes)
- [x] M4c: Six baseline themes as seed bundles (`baseline-business`, `-editorial`, `-portfolio`, `-product`, `-community`, `-minimal`), WCAG AA contrast tested
- [x] M4b: "Do not translate" option on components (`no_translate` → `translate="no"`)
- [x] M4b: `mcms.components` fully typed and documented
- [x] M4b: Checks pass on your machine (17 Dec 2026)
- [x] M4c: `mcms.design` fully typed, documented and tested
- [x] M4c: Checks pass on your machine (17 Dec 2026)

### M5: Editor

M5 is delivered in three parts: M5a (modules), M5b (saving and history) and
M5c (editing in place and pickers).

- [x] M5a: JavaScript split into ES modules (`core/`, `page/`, `theme/`, `widgets/`), behaviour unchanged (checked in headless Chrome: the same requests for the same actions)
- [x] M5a: JSDoc types with `// @ts-check` (no `tsc --checkJs` errors); Node tests for non-DOM modules
- [x] M5a: Checks pass on your machine (17 Dec 2026)
- [x] M5b: Save queue, saving indicator, leave warning, undo/redo, duplicate/copy/paste (both editors; duplicate, copy and paste in the page and layout editor)
- [x] M5b: Server operations `duplicate`, `paste`, `restore` and theme `preview`; the state carries `tree` and `created_node`
- [x] M5b: Shortcuts for undo, redo, save, copy, paste and duplicate (the rest in M5c)
- [x] M5b: Checks pass on your machine (17 Dec 2026)
- [x] M5c: In-place canvas updates (same document, scroll kept); the panel is not redrawn by its own edits
- [x] M5c: Inline text editing on the canvas (double-click, Enter or F2; Escape cancels)
- [x] M5c: Breadcrumbs above the canvas
- [x] M5c: Data picker for text and link fields; token picker for style values
- [x] M5c: Shortcuts Delete, Escape, Alt+↑/↓, Enter/F2, ? (shortcuts dialog)
- [x] M5c: Checks pass on your machine (17 Dec 2026)
- [x] Render tree panel unchanged (M5b added duplicate and copy buttons to its rows)

### M6: Plugins

M6 is delivered in three parts: M6a (format, checks, upload), M6b (store)
and M6c (updates, rollback, templates).

- [x] M6a: ZIP upload for superusers, with an at-your-own-risk warning to accept
- [x] M6a: Install checks: only declared files (plus README/LICENSE/CHANGELOG), right extensions, UTF-8 scripts and styles, valid templates, no links, size and compression limits, manifest schema; ZIPs wrapped in one folder accepted
- [x] M6a: Unreviewed plugins' editor scripts and styles load only if a superuser allows it
- [x] M6a: Files stored outside the package (`MCMS_PLUGINS_ROOT`) and served by `mcms.plugins.views.plugin_asset`; nothing copied into static folders
- [x] M6a: Plugin CSS loaded (site and editor); active plugins read from the database (all processes agree)
- [x] M6a: Dependencies enforced when turning on, off and removing
- [x] M6a: `mcms.plugins` fully typed, documented and tested
- [x] M6a: Checks pass on your machine (17 Dec 2026)
- [x] M6b: Plugin store index in `7th-Pixel-Studio/mcms-plugin-store` (format 1); install pinned commits, verified by digest (reviewed)
- [x] M6b: Store page in the admin; `manage.py mcms_plugins` (list, check, install, store, install-store, activate, deactivate, remove, allow-editor)
- [x] M6b: The store repository: index, schema, checker (same digest as MCMS), CI, CODEOWNERS, review guide
- [x] M6b: Checks pass on your machine (17 Dec 2026)
- [x] M6c: Updates (upload, command or store; on/off kept, dependencies checked) and rollback; version history; newest 3 versions kept
- [x] M6c: Plugin templates offered in the editor (`<plugin>/<template>`)
- [x] M6c: Admin: update column and buttons, versions table with rollback, removal refused before confirming when needed
- [x] M6c: Checks pass on your machine

### M7: Documentation and first release

- [x] M7b: Guides: getting started, editing, themes, data, components, plugins, several sites, deploying
- [x] M7b: API reference: settings, URLs, Python extension points, commands, page template, codes
- [x] M7b: Architecture docs and ADRs consistent with the code; layer rule enforced by a test
- [x] M7b: Checks pass on your machine
- [x] M7b-fix1: `TESTS.md`, the manual browser tests; Django adapters removed from `mcms.content`
- [x] M7b-fix1 to fix17: every `TESTS.md` section passed by hand; checks pass on your machine
- [x] M7a: mypy and ruff ratchet lists empty (`content`, `templates`, `files`, `layouts` fully typed, documented and tested)
- [x] M7a: Checks pass on your machine
- [x] M7c: Package metadata (author, e-mail, URLs, classifiers, keywords); wheel and sdist exclude caches
- [x] M7c: `scripts/smoke_test_wheel.py`: the built wheel installed in a new environment and new project, *Getting started* followed, site and editors checked; run by CI (job **Package**) and before every release
- [x] M7c: Release workflow: TestPyPI dry run (run by hand), PyPI on a `v*` tag, both with Trusted Publishing; release checklist ([Releasing](#releasing))
- [x] M7c: Checks and the smoke test pass on your machine
- [x] M7c: One-time setup done (trusted publishers, GitHub environments)
- [x] M7c: TestPyPI dry run checked
- [x] First release of `django-mcms` on PyPI (0.1.0, 19 Dec 2026)

### Guiding principle for M8 onwards

**Developers own the data; MCMS owns the presentation.** Data structures are
ordinary Django models in ordinary Django apps, with ordinary migrations;
MCMS shows them through data sources registered in code (already in place
since M3a: field allow-lists, lookups such as `--url.slug--`, filters,
ordering, pagination). Business logic stays in developer code, and MCMS
offers clear places to connect it. MCMS does not store data structures in
the database: no custom fields defined in the admin, no schema builder in
the browser, no Python in plugins, no role system beside Django's groups and
permissions. A feature that brings heavy dependencies or is needed by few
sites goes in a separate package, not in `django-mcms`.

### M8: Animations and effects

Part of 0.2.0 (decisions of 2026-12-18 and 2026-12-21). Design in ADR-008
Amendment 2 and `mcms.design.motion`.

- [x] A. Element motion: global fields `motion`, `motion_trigger` (`in-view`,
  `load`, `loop`), `motion_duration`, `motion_delay`; rendered as
  `mcms-motion`, `data-mcms-motion` and CSS custom properties; bundled
  plugin `mcms_motion` for "in view" (nothing hidden without JavaScript);
  `prefers-reduced-motion` in every theme's CSS; an **Animation** section
  (with **Play**) in the page editor; `render.motion_ignored` for unknown
  names and bad durations
- [x] B. Effects: `Theme.effects`, imported, exported, stored, checked
  (no `extends` or nested effects; styles may name only declared ones) and
  compiled to `.effect-<name>`; merged under theme styles that list them;
  classes on elements whose style lists them; an **Effects** section in the
  page editor; optional tokens (`OPTIONAL_TOKENS`)
- [x] C. Theme editor: **Animations** and **Effects** in the tree, keyframe
  editor, effect style editor, effects check boxes on theme styles, add and
  delete (refused while used), **Play on the sample page**; the sample page
  shows every animation and effect (checked in headless Chrome)
- [x] D. Starter animations and effects in the default theme; default theme
  layout overhaul (sites looked broken: `main` became a row, body styles
  never applied, unreadable inverse sections, stray margins); document
  base CSS; new variants (section `hero`, cluster `center`/`spread`,
  paragraph `lead`/`muted`); baseline bundles regenerated by
  `scripts/build_baseline_bundles.py` with a new layout and home page using
  animations and effects (checked in headless Chrome, desktop and mobile);
  guides, API reference, ADR, glossary, CHANGELOG and `TESTS.md` section 13
- [x] Checks pass on your machine (21 Dec 2026)
- [x] `TESTS.md` section 13 (and 6) passed by hand (21 Dec 2026)

### M9: Theme export and import

Part of 0.2.0. The JSON format exists already (`theme.json` in seed bundles,
checked by `mcms_theme check`); M9 adds the parts people use.

- [x] **Export** button on the theme admin (and in the theme editor, where
  it exports the working copy): downloads the theme as
  `<identifier>.json` (with `"mcms_theme_format": 1`), including M8's
  animations and effects
- [x] **Import theme** on the theme admin: upload a `.json` file (at most
  2 MB, UTF-8 JSON); the theme checker runs first and a theme with errors
  is refused, with each error and its place in the file
- [x] An existing identifier asks for a choice: replace the theme (it keeps
  its id, sites and active flag) or import it as a copy under a new
  identifier and name
- [x] Import and export limited to users allowed to add and change themes
  (superusers by default)
- [x] `mcms_theme export THEME [--output FILE]` and
  `mcms_theme import FILE [--replace | --as-copy IDENTIFIER [--name NAME]]`;
  `mcms_theme check` on a stored theme now includes its effects
- [x] Exporting then importing gives back the same theme (tested for the
  default and the six baseline themes); service in `mcms.design.transfer`
- [x] Guide (*Themes*), API reference (commands), `mcms.design` docs,
  CHANGELOG and `TESTS.md` section 6
- [x] Checks pass on your machine (21 Dec 2026, after M9-fix1: the import
  form's field renamed `theme_text`)
- [x] `TESTS.md` 6.10 to 6.14 passed by hand (21 Dec 2026)

### M10: Viewer context and access rules

Part of 0.2.0. A feature of django-mcms that every project can use and none
has to: with no access rules, every page renders for everyone, as before.
It knows nothing about payments or sign-up; those belong to the project (or
to the possible membership package).

- [x] **Viewer context** (`mcms.core.access`): built once per request
  (`viewer_for`) from Django (signed in, staff, groups, name);
  `MCMS_VIEWER_CONTEXT` names a project function that adds fields (never
  replacing the built-in ones; a failure adds nothing)
- [x] The viewer in expressions, read-only (`--viewer.signed_in--`,
  `--viewer.tier--`)
- [x] **Access rules** (`AccessRule`) on pages (`PageModel.access`,
  migration `mcms_pages.0004`), elements (global `access*` fields) and data
  sources (`access`, `for_viewer`, and `field_access` for single fields,
  added at the owner's request: refused viewers read them as empty and may
  not filter or order by them): everyone, guests, signed-in, staff,
  groups, or a condition (`is`, `is not`, `is one of`, `is at least`, `is
  at most`)
- [x] Checked on the server only; a rule that cannot be read hides the
  element (`render.access_invalid`) or lets only staff see the page
- [x] Locked pages: sign in (guests to `LOGIN_URL` with `next`; others a
  403 "No access" page), another page (with `?next=`), or a 404. The
  preview is done with element rules on an open page (documented)
- [x] Locked pages kept out of the sitemap and search; members-only text
  not stored for search; viewer-dependent responses `Cache-Control:
  private` and `Vary: Cookie`
- [x] Editor: an **Access** section on elements and **Preview as** on the
  canvas; a page's access is in its admin settings (**Who can see this
  page**), with the other page settings
- [x] `mcms.render` stays user-agnostic: `Renderer.render(viewer=…)`; a
  guest when omitted; the editor passes `EVERYTHING`
- [x] ADR-018; guide *Access and members* (with connecting billing); API
  reference (settings, Python, codes, frontend); `TESTS.md` section 14;
  the demo has a sign-in page
- [x] Checks pass on your machine, with the migration (21 Dec 2026, with
  M10-fix1: field rules)
- [x] `TESTS.md` section 14 passed by hand (21 Dec 2026)

### M11: Documentation site and release 0.2.0

The Markdown in `docs/` stays the only source of the documentation; M11
builds it into a website on GitHub Pages, one copy per release, and adds
diagrams of how MCMS works inside. Supersedes the 2026-12-17 decision of
having no documentation site.

- [x] Site generator: **Sphinx** with MyST Markdown, the PyData theme and
  `sphinxcontrib-mermaid` (`docs/conf.py`). Material for MkDocs was not a
  candidate: it is in maintenance mode and incompatible with MkDocs 2.0.
  The tools are in the `docs` dependency group, never in the package's
  dependencies. The pages stay plain Markdown that reads well on GitHub;
  links between `.md` files become links between pages
- [x] Two parts: **Using django-mcms** (guides, API reference, changelog)
  and **Building django-mcms** (overview, architecture, ADRs, packages,
  glossary, and this file as *Developing django-mcms*: setting up,
  conventions, checks, releasing), from `docs/index.md`
- [x] Diagrams in Mermaid, which GitHub also shows:
  [How MCMS works](docs/Architecture/05-How-MCMS-works.md) has the layer
  map, a page request (with access rules and locked pages), rendering one
  element, loading a data context, an editor change, theme compiling,
  plugin installs (store and ZIP), a form submission and seed loading
  (all nine checked in a browser)
- [x] Versioned on GitHub Pages
  (`https://7th-pixel-studio.github.io/django-mcms/`): each release in its
  own folder (`/0.2.0/`), `/latest/` for the newest release, `/dev/` from
  `main`, a version menu on every page and a banner on old versions
  (`scripts/publish_docs.py`, tested)
- [x] `.github/workflows/docs.yml` builds the site on every push and pull
  request (any warning, such as a broken link between pages, fails),
  publishes `dev/` from `main`, and publishes the release when
  `release.yml` calls it on a `v*` tag; `scripts/check.py` has a `docs`
  check, skipped until `uv sync --all-packages --all-extras --group docs`
- [x] `pyproject.toml` Documentation URL points at the site; README links
  to it
- [ ] ~~Optional: the 0.1.0 documentation built once from the `v0.1.0`
  tag~~ Not done: the 0.1.0 pages predate the site's index and would fail
  the warning-free build; they stay readable on GitHub at the `v0.1.0` tag
- [x] DEVELOPMENT.md and the docs agree: the site includes this file and
  `CHANGELOG.md` instead of copying them
- [x] Checks pass on your machine (with the `docs` group), after M11-fix1
  (a test compared theme exports as text, which Postgres reorders: O7); the
  site checked in a browser
- [x] GitHub Pages turned on; `main` changes through pull requests only
- [x] **Release 0.2.0** (with M8 to M11), 21 Dec 2026

### M12: Content essentials

Toward 1.0.0, in three deliveries. Released in 0.3.0.

**M12a: media (and O7)**

- [x] O7: `mcms.core.models.OrderedJSONField` keeps the order of JSON keys
  on every database; used for themes, page and layout trees and form
  submissions (migrations without table changes); tested against a
  simulation of Postgres's ordering and, in CI, on Postgres
- [x] Optional extras: `images` (Pillow) and `all`; documented in the API
  reference; CI runs the tests once without extras
- [x] Image sizes and smaller WebP copies on upload (`MCMS_IMAGE_WIDTHS`,
  `_QUALITY`, `_MAX_PIXELS`), deleted with their file; `srcset`, `sizes`,
  `width`, `height` for library images (`Renderer(image_lookup=…)`);
  `mcms_images rebuild|status`; system check `mcms_files.I001`
- [x] Alt text per file: used for images placed with empty alt text, and
  filled in when an image is chosen in the editor
- [x] Focal point per image, chosen by clicking it on the file's page;
  `--mcms-focal` and `object-position` in the base CSS
- [x] Folders (paths on files): upload into a folder, folder filter in the
  library, folder menu in the picker, move a selection
- [x] Package pages, API reference (settings, commands, codes, frontend,
  extras), guides (*Getting started*, *Editing pages*, *Deploying*),
  CHANGELOG, `TESTS.md` section 15
- [x] Checks pass on your machine (with migrations `mcms_files.0002`,
  `mcms_design.0002`, `mcms_layouts.0002`, `mcms_pages.0005`), after
  M12a-fix1 (a test helper) and M12a-fix2 (empty copy folders removed)
- [x] `TESTS.md` section 15 passed by hand (21 Dec 2026)

**M12b: shared sections** (decisions: drafts and publishing; a section in
use cannot be deleted; no sections inside sections; allowed in pages and
layouts; a section sees only the visitor's and the address's data)

- [x] New Features package `mcms.sections` (ADR-019): sections per site,
  with a draft and a published version, identifiers fixed once created
- [x] The `shared_section` component; the renderer shows the published
  section (`Renderer.render(sections=…)`, `SiteSections`), with the root
  data only; nested and missing sections show nothing (a note in the
  editor) and are reported
- [x] Admin list (state, where used), delete refused while used; the "MCMS
  Editors" group gets the permissions
- [x] Section editor (page editor with Publish, without the Shared section
  element; nesting refused); in page and layout editors the `section` field
  offers the site's sections, **Edit shared section**, **Make it part of
  this page** (`detach_section`); checked in headless Chrome
- [x] Search text includes sections; publishing a section rebuilds it for
  the pages placing it; `mcms_reindex` includes sections
- [x] Package page, ADR, API reference (URLs, Python, codes), guide
  (*Editing pages*), glossary, CHANGELOG, `TESTS.md` section 16
- [x] Checks pass on your machine (migration `mcms_sections.0001`), after
  M12b-fix1 (tests and a type annotation)
- [x] `TESTS.md` section 16 passed by hand (21 Dec 2026)

**M12c: menus**

- [x] New Features package `mcms.menus` (ADR-020); menus per site, saved
  live; links to a page (by id: path and title follow the page) or an
  address (checked: no script), three levels, at most 200 links
- [x] Admin links editor (`mcms_menus/menu_editor.js`: add, nest, move,
  remove; JSON when JavaScript is off); links checked on save against the
  site's pages; the "MCMS Editors" group gets the permissions
- [x] The `menu` component; the renderer writes nested lists with the
  current page marked and leaves out links the viewer may not see
  (`Renderer.render(menus=…)`, `SiteMenus`); missing menus reported
- [x] Responsive CSS in every theme (`mcms.design.menu`): a column on
  narrow screens (opened: a panel over the page below the button, at the
  owner's request), a row with drop-downs from the theme's `md`
  breakpoint, from the theme's tokens; bundled plugin `mcms_menu` (menu
  button, sub-menu buttons, a chosen link closes the menu, Escape, click
  outside); without JavaScript every link reachable. Checked in headless Chrome at 1280 and 390 pixels, with and
  without the script
- [x] Page and layout editors: the `menu` field offers the site's menus and
  **Edit menu**; checked in headless Chrome
- [x] Package page, ADR, API reference (frontend, Python, codes), guides
  (*Editing pages*, *Themes*, *Plugins*), glossary, CHANGELOG, `TESTS.md`
  section 17
- [x] Checks pass on your machine (migration `mcms_menus.0001`), after
  M12c-fix1 (phone panel over the page, a chosen link closes the menu, at
  the owner's request) and M12c-fix2 (a test)
- [x] `TESTS.md` section 17 passed by hand (21 Dec 2026)

### M13: Plugin settings and common plugins

Toward 1.0.0. Plugins still never run Python. In two parts (decisions:
settings per site, superusers only, public with secret-looking names
refused, values reach templates, scripts and CSS; setting types are the
existing content fields).

**M13a: plugin settings**

- [x] `"settings"` in `plugin.json`: each an MCMS content field (`text`,
  `long_text`, `integer`, `float`, `boolean`, `choice`, `color`, `url`,
  `email`, `date`, `time`, `datetime`) with label, help text, default,
  required and per-type limits, checked with the manifest
  (`mcms.plugins.setting_fields`); `ColorField` added to `mcms.content`
- [x] Values per site (`PluginSettingsModel`, migration
  `mcms_plugins.0004`); empty or no longer valid values use the default
- [x] **MCMS Plugins › Plugin settings** for superusers: a form built from
  the plugin's settings
- [x] On pages: `--plugin.<plugin>.<setting>--`; JSON and
  `window.MCMS.pluginSettings()` (`static/mcms/plugin_settings.js`) before
  the plugins' scripts; colour and number settings as CSS custom properties
- [x] Plugin format reference, guide (*Plugins*), API reference
  (frontend), content fields, glossary, CHANGELOG, `TESTS.md` section 18
- [x] Checks pass on your machine (migration `mcms_plugins.0004`)
- [x] `TESTS.md` section 18 passed by hand

**M13b: common plugins** (each in its own repository,
`7th-Pixel-Studio/mcms-plugin-<name>`, listed in `mcms-plugin-store` after
review). Plugins that use settings or the hooks need an MCMS released after
0.2.0, which refuses them; **release 0.3.0 before listing them in the
store**.

- [x] Plugin hooks: global fields `plugin` and `plugin_options`
  (`data-mcms-plugin`, `data-mcms-plugin-options`); API reference
  (frontend), guide, components, glossary, CHANGELOG, `TESTS.md` section 19
- [x] Batch 1: cookie consent (`cookie_consent`: Accept/Reject banner, a
  *Cookie settings* link, `window.MCMS.consent`), analytics (`analytics`:
  Plausible, Fathom, Matomo or GA4; GA4 and Matomo wait for consent),
  countdown (`countdown`)
- [x] Batch 2 (decisions: one tabs plugin whose tabs become an accordion on
  phones; slider autoplay off unless a slider asks for it, with pause;
  lightbox for galleries and for single images that opt in; captions in the
  lightbox; grid, masonry and justified layouts; slides of any content):
  `tabs`, `slider`, `gallery`; charts 1.0.1 (filtered elements hidden in
  every theme)
- [ ] `TESTS.md` section 21 passed by hand
- [x] Batch 3: pricing table (`pricing`: featured plan, badge, ticks, a
  billing-period switch), testimonials (`testimonials`: grid, masonry or one
  quote; star ratings; work inside the slider), social sharing (`share`:
  plain share links, Copy link, the phone's share sheet; no outside
  scripts), map embed (`map`: OpenStreetMap by default, loaded on click, or
  at once after cookie consent if the site chooses; Google as a choice)
- [x] 0.3.1: the document base keeps `[hidden]` elements hidden whatever
  the theme's `display` (found with the batch 2 plugins)
- [ ] `TESTS.md` section 22 passed by hand; **release 0.3.1**
- [x] `requires_mcms` in `plugin.json` and store releases
  (`mcms.plugins.requirements`): plugins for another MCMS version are
  refused with a clear message; the store offers the newest release a site
  can use
- [x] Charts (`charts`): bar, horizontal bar, line, pie and donut charts,
  drawn as SVG with no outside library, from elements in the page (one
  per value, `charts:point`), which can repeat over a data context; values
  on hover, focus and tap; a click filters elements of a group
  (`charts:filter`) or opens an address; series toggles; **Show data**
- [x] Back to Top 1.2.0 (`pixel_back_to_top`): settings (label, side,
  distance, colours), above the cookie banner, `requires_mcms`
- [x] Each plugin checked with `mcms_plugins check` and in a browser with
  two baseline themes, desktop and phone
- [x] Checks pass on your machine; `TESTS.md` sections 19 and 20 passed by
  hand
- [x] **Release 0.3.0** (M12, M13a, the MCMS part of M13b), 22 Dec 2026
- [ ] The plugins' repositories created and listed in the store, each
  release with `"requires_mcms": ">=0.3.0"`
- [ ] Later for charts: stacked bars and area charts, charts drawn from a
  Table in the page, filters kept in the address
  (`?posts=Guides`), value labels on bars

### M14: Theme store

Toward 1.0.0, in two deliveries; **0.4.0** is released after M14b.
Decisions (22 December 2026): each installed version is its own theme
(updates install beside; sites switch when ready); a starter loads into any
site and never overwrites (taken names and paths get new ones); also an
export of a theme as a store package, and previews inside the admin.

**M14a: MCMS** (`mcms.themestore`, ADR-021)

- [x] Theme packages (`mcms.themestore.package`): a seed bundle with a
  store manifest (`mcms_theme_package`, identifier, version,
  `requires_mcms`, credits); only listed files; the theme checked; layouts
  with their content element; pages with plain paths; only MCMS's
  components and bundled plugins' hooks; no data contexts or shared
  sections; pictures `data:` or Unsplash with credits shown on the page;
  the plugin store's digest; folders and ZIP archives (GitHub's), `.git`
  left out
- [x] Store index (`themes`, releases pinned like plugins) and client;
  install from the store (refused before downloading when the MCMS does
  not fit; digest checked) or from a package file; each version beside the
  others (`business`, then `business-1-1-0`); `StoreThemeModel` keeps the
  source and the starter
- [x] Starters: a plan (renames listed), then loading in one transaction,
  drafts unless published, optionally using the theme
- [x] Export: `export_package` writes a theme and a site's pages (with their
  layouts) as a package and checks it
- [x] Admin (superusers): **Store themes** (installed versions, sites, source,
  **Load starter**), **Theme store** (screenshots, install, install beside),
  preview page (the store's preview in a sandboxed frame, desktop and
  phone, any version); a **Theme store** link above the theme list
- [x] `mcms_theme store`, `install-store`, `install-package`,
  `check-package`, `starter`, `export-package`
- [x] Docs: guide (*Themes*), `mcms.themestore`, ADR-021, commands,
  settings, Python API, glossary, layers; `TESTS.md` section 23
- [x] Checks pass on your machine (after fix 1: `--release` instead of
  `--version`, which Django commands already have)
- [ ] `TESTS.md` section 23 passed by hand

**M14b: the store**

- [x] `7th-Pixel-Studio/mcms-theme-store`: `index.json`, schema,
  `check_index.py` (standard library: structure, downloads, listed files,
  identifier, version, `requires_mcms`, digest), `check_packages.py`
  (MCMS's own `check_package` on each release at its commit), CI (both,
  plus the previews as an artifact for reviewers), CODEOWNERS
  (`theme-reviewers`), review guide, pull request template, tests
- [x] **Previews built by the store**: `build_previews.py` installs each
  release in a fresh MCMS, loads its starter (published, theme in use) and
  saves every page as static files with their scripts and styles;
  `screenshot_previews.py` takes `desktop.png` (1280 x 800) and `phone.png`
  (390 x 844) with reduced motion; a workflow publishes them on the store's
  GitHub Pages under `/previews/<theme>/<version>/`, with a list of themes
  at the top, on every change and weekly
- [x] The six baseline themes as packages, together in
  `7th-Pixel-Studio/mcms-themes` (one folder each, one review per commit),
  version 1.0.0, `requires_mcms >=0.4.0`; a check script and CI that print
  the digests
- [x] **0.4.0** prepared: version, changelog

**M14c: richer starters (before 0.4.0)**

Decisions (22 December 2026): both shared sections and editor templates;
a theme's missing plugins are offered and installed with it (superuser
confirms), refused if they cannot be provided; 0.4.0 waits for this;
placeholder pictures drawn in each theme's colours.

- [x] Package format: `sections` (placed only by the package's pages and
  layouts; none inside a section or template), `templates` (kinds section,
  component, page), `plugins` (identifier, `requires`; hooks must name a
  bundled or listed plugin); `bundled_plugins()` now finds the bundled
  plugins (it found none before)
- [x] `plugin_needs`, `provide_plugins`, `PluginsNeededError`;
  `with_plugins` on both installs; the admin's plugins page;
  `--with-plugins`; the starter page and `starter` command warn about
  plugins that are not ready
- [x] Starters create shared sections (published; renamed when taken, and
  the pages and layouts placing them follow)
- [x] Editor templates from the site's store theme
  (`mcms.templates.providers`, `theme:<id>/<template>`, shown as from the
  theme)
- [x] Export carries shared sections, a store theme's templates and the
  hooked plugins
- [x] Store index releases may list `plugins` (shown before installing;
  the store's checker compares them with the manifest); previews install
  each release's plugins in a fresh plugin folder
- [x] The six starters rebuilt for their kind of site: five pages, two
  layouts, shared sections and templates each; plugins Testimonials and
  Tabs (Business), Countdown and Gallery (Community), Share (Editorial),
  none (Minimal), Gallery (Portfolio), Pricing, Tabs and Testimonials
  (Product)
- [ ] Checks pass; `TESTS.md` sections 23 and 25 by hand; **release
  0.4.0**; list the plugins the themes need in the plugin store; then push
  `mcms-themes` and `mcms-theme-store`, list the six themes, and pass
  `TESTS.md` section 24

### M15: Caching

Toward 1.0.0. Last before the freeze, so it covers every feature before it.

- [ ] The renderer marks each part of a page as static or dynamic. Dynamic:
  data contexts, URL values, search, forms (their security token), parts
  with access rules, and anything that reads the viewer
- [ ] Static parts rendered once and kept in Django's cache; dynamic parts
  rendered on every request and put in place
- [ ] Cache keys include the published page version, layout, theme, active
  plugins and their settings, so publishing or changing any of them
  refreshes the page; pages with no dynamic part cached whole
- [ ] Optional: a data source may allow its results to be cached for a
  short time (set in code)
- [ ] Settings to turn caching off and to choose the cache; a guide section
  in *Deploying*; tests that a change always shows after publishing
- [ ] Checks pass on your machine

### M16: Release 1.0.0

- [ ] Public API settled in `docs/API/`; anything not ready is marked
  internal or removed
- [ ] Documentation complete in both parts of the site; every diagram
  current
- [ ] Known issues reviewed: none left in *Security* or *Wrong results*
- [ ] Release 1.0.0; from then on, breaking changes only in a major
  release (Semantic Versioning)

### Possible future projects

Not planned; each would be a separate package or tool unless decided
otherwise.

- **Membership package** (for example `django-mcms-membership`): visitor
  accounts through allauth, tiers, subscriptions, account pages, and a
  viewer function for M10. Billing through an adapter per provider:
  payment gateways (Stripe, PayPal, Braintree), merchants of record that
  handle sales tax (Paddle, Lemon Squeezy), billing platforms (Chargebee,
  Recurly) and regional providers, including mobile money where renewals
  may be reminders rather than automatic charges. To be built first
  inside a real project, then extracted.
- **Site-to-theme tool**: studies a site in a headless browser, turns its
  colours, type and spacing into tokens, maps its sections to components
  and writes a seed bundle; placeholder content unless the site belongs
  to the user or their client.
- **Page export and import as JSON**: a page with a list of what it needs
  (layout, templates, plugins, data sources, media), checked on import;
  a ZIP to carry media to another installation.
- **WordPress importer**: pages, posts and media from a WordPress export
  file.

---

## Decision log

Decisions agreed with the project owner. Architectural ones are also recorded as ADRs.

| Date | Decision | Recorded in |
| --- | --- | --- |
| 2026-12-16 | One distribution, `django-mcms`, with sub-packages `mcms.*` | ADR-016 |
| 2026-12-16 | The runtime package is `mcms`; the demo is `mcms-demo` | ADR-016 |
| 2026-12-16 | Demo uses SQLite; production recommends Postgres; any Django database must work | this file |
| 2026-12-16 | Existing migrations and data may be discarded during the overhaul | this file |
| 2026-12-16 | Publish on public PyPI (a private index remains an option) | this file |
| 2026-12-16 | Editors are members of an "MCMS Editors" group, limited to assigned sites; any editor can publish | M1 (ADR to follow) |
| 2026-12-16 | Several sites per installation; themes, plugins and media shared; layouts and pages per site | M1 (ADR to follow) |
| 2026-12-16 | Tokens are shared roles, not per component; `clamp()` allowed; `rgba()` becomes eight-digit hex | M4 (ADR-008 amendment) |
| 2026-12-16 | Editor JavaScript uses native ES modules with no build step | M5 |
| 2026-12-16 | Two kinds of add-on: built-in extensions (Python, in `mcms.contrib`) and declarative plugins | M6 (ADR-015 update) |
| 2026-12-16 | Store plugins come only from the 7th Pixel Studio store; listings approved by organisation members; all public | M6 |
| 2026-12-16 | ZIP plugin upload kept for superusers, at the user's risk, with safety checks | M6 |
| 2026-12-16 | No translated pages; pages declare their language and components can opt out of translation | M3, M4 |
| 2026-12-16 | Python 3.13 and Django 6 are the minimum versions | `pyproject.toml` |
| 2026-12-16 | Sites use `django.contrib.sites`; `SiteSettings` holds each site's theme and editors | ADR-017 |
| 2026-12-16 | Demo content ships as seed bundles; the minimal theme's identifier became `stillform-minimal` (it clashed with the blog theme) | M1b |
| 2026-12-16 | CI and releases through GitHub Actions; PyPI trusted publishing | `.github/workflows/` |
| 2026-12-17 | 51 role tokens: the proposed 48 plus `color.info`, `size.control-height` and `size.icon`; M4 in three parts | ADR-008 Amendment 1 |
| 2026-12-17 | Documentation stays Markdown in `docs/` (no documentation site); superseded on 2026-12-21 | M7b |
| 2026-12-17 | The first release is 0.1.0, published at the end of M7c; until 1.0 a minor release may change the documented API | M7b, `docs/API/README.md` |
| 2026-12-17 | The public API is what `docs/API/` documents; everything else is internal | M7b |
| 2026-12-18 | Animations and effects come after the first release: 0.1.0 is released and deployed first, then M8 (0.2.0) | M8 |
| 2026-12-21 | Developers own the data, MCMS the presentation: data structures stay Django models registered in code; no admin-defined fields or schema builder | [Guiding principle](#guiding-principle-for-m8-onwards) |
| 2026-12-21 | 0.2.0 holds M8 to M11 (animations and effects, theme export and import, viewer context and access rules, documentation site); M12 to M16 lead to 1.0.0 | Milestone tracker |
| 2026-12-21 | Viewer context and access rules are a built-in, optional feature, independent of any billing provider | M10 |
| 2026-12-21 | Documentation source stays Markdown in `docs/`, now also built into a versioned site on GitHub Pages with Mermaid diagrams (supersedes 2026-12-17) | M11 |
| 2026-12-21 | Theme store like the plugin store; previews built by the store on its GitHub Pages; sample and starter pages use only bundled plugins; Unsplash images linked with credits; optional starter bundles | M14 |
| 2026-12-21 | Membership and billing, the site-to-theme tool, page export and import, and a WordPress importer are possible future projects, not planned | [Possible future projects](#possible-future-projects) |
| 2026-12-21 | Element motion lives in global component fields (`motion*`); effects are theme styles compiled to `.effect-<name>`; in-view animations need the bundled `mcms_motion` plugin but never hide content without it | ADR-008 Amendment 2 |
| 2026-12-21 | Viewer context and access rules in core (`mcms.core.access`), rules checked on the server only, failures fail closed, page access in the page's admin settings, previews made with element rules | ADR-018 |
| 2026-12-21 | Baseline bundles are generated by `scripts/build_baseline_bundles.py`; a test keeps the files and the script in step | M8 |
| 2026-12-21 | No separate milestone for developer data sources: the Internal data context (M3a, M3b) already covers them | this file |
| 2026-12-21 | The documentation site is built with Sphinx, MyST Markdown, the PyData theme and Mermaid, and published on GitHub Pages from the `gh-pages` branch, one folder per version | M11 |
| 2026-12-21 | Plugin hooks are global fields (`plugin`, `plugin_options`); common plugins live in their own repositories (`mcms-plugin-<name>`) | M13b |
| 2026-12-21 | Charts take their data from elements in the page (one per value, optionally repeated over a data context), not from options or tables; a click can filter the page or open an address | M13b |
| 2026-12-21 | Plugins declare the MCMS versions they work with (`requires_mcms`); 0.3.0 is released for the M13b plugins | M13b |
| 2026-12-22 | The document base keeps `[hidden]` elements hidden with `!important` (except `until-found`), so scripts can hide any element whatever the theme's `display`; released as 0.3.1 | M13b |
| 2026-12-22 | Batch 3 plugins load nothing from outside until a visitor asks: share buttons are plain links, maps wait for a click (or cookie consent, if the site chooses) | M13b |
| 2026-12-22 | Theme store: each installed version is its own theme (updates install beside); starters load into any site and never overwrite; themes can be exported as store packages; previews shown inside the admin; 0.4.0 after M14 (ADR-021) | M14 |
| 2026-12-22 | The six store themes share one repository (`mcms-themes`, a folder each); previews are rendered by the released MCMS itself (fresh database, starter loaded) rather than by a separate renderer, so they match what a site shows | M14b |
| 2026-12-22 | Theme packages bring shared sections, editor templates and the plugins they need; missing plugins are installed with the theme after a superuser agrees; starters are made per kind of site; 0.4.0 waits for this (ADR-021 points 8 and 9) | M14c |
| 2026-12-21 | Optional dependencies are extras named after their feature (`images`), all also in `all`; a missing extra never stops a site, its feature falls back and a system check names the extra | M12a, `docs/API/README.md` |
| 2026-12-21 | Pillow is optional (`django-mcms[images]`), recommended in *Getting started*; images get resized copies (never cropped) and a focal point; per-screen crops ("art direction") are not planned | M12a |
| 2026-12-21 | Plugin settings: declared as MCMS content fields, set per site by superusers, public (secret-looking names refused); reach templates (`--plugin.…--`), scripts (`window.MCMS.pluginSettings`) and CSS (custom properties) | M13a |
| 2026-12-21 | Menus are a package of their own (`mcms.menus`, Features), saved live; links to pages (following them) or checked addresses, three levels; responsive from the theme's `md` breakpoint and tokens; bundled `mcms_menu` plugin, every link reachable without it | ADR-020 |
| 2026-12-21 | Shared sections are a package of their own (`mcms.sections`, Features, after `pages` and `layouts`), with drafts; in use means not deletable; no nesting; pages and layouts may place them; a section sees only the visitor's and the address's data | ADR-019 |
| 2026-12-21 | M12 is split into M12a (media and O7), M12b (shared sections, linked, with "make it part of this page") and M12c (menus: pages or links, three levels, one editor per site, responsive) | M12 |

---

## Known issues

Found in the review of 16 December 2026. Each is fixed in the milestone shown.

### Security

| ID | Issue | Status |
| --- | --- | --- |
| S1 | Editor operation endpoints have no login or permission check | Fixed M1a |
| S2 | File picker list and upload have no login check; file type trusted from the browser | Fixed M1a |
| S3 | Data values inserted into pages without HTML escaping | Fixed M1a |
| S4 | Attribute values not escaped; some written without quotes | Fixed M1a |
| S5 | Expressions can read any attribute, including Python internals | Fixed M1a; full allow-list M3a |
| S6 | JSON data sources can open any file on the server | Fixed M1a |
| S7 | Renderer stores the request's CSRF token on a shared object | Fixed M1a |
| S8 | The published-version lookup discarded its status filter, so unpublished drafts were shown on the public site | Fixed M1a |
| S9 | The file library's bulk delete did not check the delete permission: a staff user allowed only to view files could delete them | Fixed M7a |
| S10 | URL attributes (`href`, `src`, a form's `action`…) rendered `javascript:` URLs, from an editor or from data, so a link could run script with the visitor's (or an editor's) session | Fixed M7b |

### Wrong results

| ID | Issue | Milestone |
| --- | --- | --- |
| C1–C3 | Expression parsing: single inline expressions and dot-less names not resolved; ordinary text misread | Fixed M3a |
| C4 | Binding a link `href` to data fails validation and stops the page | Fixed M3a |
| C5–C6 | Database pagination reads the wrong URL parameter; queries have no ordering | Fixed M3a |
| C7–C8 | Unknown data context type and `get_page` error handling | Fixed M3a |
| C9–C10 | Theme editor preview renders a `Page` as a tree; previews use the start-up theme | Fixed M2 |
| C11 | `Page.clone()` drops the layout | Fixed M1a |
| C12–C13 | Adding a layout in the admin crashes; `LayoutManager.create_new` shares a default tree | Fixed M1a |
| C17 | Page, layout and theme repositories raised `DoesNotExist`/`AttributeError` instead of their documented errors | Fixed M1a |
| C18 | Adding a theme in the admin needed `default-theme.json`, which did not exist | Fixed M1a |
| C14 | Page editor: selected layout stored under the wrong key; `initializeCanvas` defined twice | Fixed M5a |
| C15–C16 | Animations not compiled; custom breakpoints ignored and `sm`/`md` overlap | Fixed M4a |
| C19 | `mcms.core.checks` used three check ids that did not exist, so a bad setting crashed the system checks | Fixed M1b |
| C20 | The page editor failed to open in a fresh process (plugin assets not prepared), introduced in M1a | Fixed M1b |
| C21 | `PageSerializer` dropped the page's layout | Fixed M1b |
| C22 | `ThemeModel.id` defaulted to `uuid.uuid4()` (called once at import), so every theme created without an id got the same id | Fixed M1b |
| C23 | Saved node styles lost `effects`, `animations`, `extends` and `responsive`, and state styles came back as dicts (the CSS compiler then failed) | Fixed M2 |
| C24 | `Style.clone()` dropped `effects` | Fixed M2 |
| C25 | Theme editor "add token" always failed (wrong registry call) | Fixed M2 |
| C26 | `RenderTree()` without a root shared one root node between all such trees | Fixed M2 |
| C27 | Comparing a `RenderTree` with another type raised instead of returning `False` | Fixed M2 |
| C28 | Page editor endpoints failed when the request had no `layout` key; editor pages with a malformed id gave 500 | Fixed M2 |
| C29 | `page_editor.js` had a syntax error (`=is string(…)`), so the page editor did not start | Fixed M5a |
| C30 | Page editor: data context query edits were parsed as JSON text and always rejected; the root's tree controls got the wrong arguments | Fixed M5a |
| C31 | Theme editor: editing a colour token raised a `ReferenceError`; a missing responsive type crashed the "add property" dialog; token names like `space.2xl` were rejected | Fixed M5a |
| C32 | Both editors relied on implicit globals and Python-style `f(x = 1)` calls, which fail in modules and strict mode | Fixed M5a |
| C33 | Editor requests could overtake each other, so a slower answer could undo a newer change; theme previews sent in parallel could drop each other's change, and saving the theme within half a second of an edit saved it without that edit | Fixed M5b |
| C34 | The canvas lost the selection outline after every change | Fixed M5b |
| C35 | Page editor: changes to fields other than the text, style and non-boolean attributes (a heading's level, check boxes, variants…) were shown but never saved; choice values were sent as text (`"2"`), which the server refuses for numbers | Fixed M5c |
| C36 | Page editor: every answer from the server reloaded the canvas and redrew the Properties panel, losing the scroll position and the focus while typing | Fixed M5c |
| C37 | Uploaded plugins were installed inside the MCMS package (`plugins/bundled`), the upload was written to `plugins/static/temp` under the browser's file name, and an installed plugin was not loaded again after a restart | Fixed M6a |
| C38 | A refused plugin upload gave a server error page; a second version of an installed plugin failed with a database error | Fixed M6a |
| C39 | The "Page Navigation" template could not be added in the editor: its buttons had a `direction` value the component does not have, and lacked required values | Fixed M7a |
| C40 | Selection fields compared `minimum_items`/`maximum_items` with the number of choices instead of the selected values; no choices crashed; decimal, URL and slug checks crashed on empty values | Fixed M7a |
| C41 | The Django decimal builder made fields without digits (invalid for Django); the URL and slug builders were registered as "text"; the field registry knew only the text field | Fixed M7a |
| C42 | The file picker listed files in random order (by UUID); a dead `files/storage.py` (with a broken import) sat beside the `storage` package; `InvalidFileInfoError` was not a `FileError` | Fixed M7a |
| C43 | Template JSON with a missing key raised `KeyError`, and the tree had to be a JSON string | Fixed M7a |
| C44 | The editor worked only with its URLs under `/admin/`: endpoint and file picker URLs and the login redirect were written into the code | Fixed M7b |
| C45 | Three settings (`MCMS_SITE_NAME`, `MCMS_ENABLE_CACHE`, `MCMS_JSON_INDENT`) were declared and checked but never used; two empty system checks | Removed M7b |
| C46 | An attribute whose field has another name (the form's `accept-charset` from `accept_charset`) dropped the whole element when set, and its value was validated under the wrong name | Fixed M7b |
| C47 | The data context editor dropped a query's pagination when the panel opened (the next edit of any other field saved the query without it); changing Key or Per Page replaced the whole query; turning pagination on showed its fields only after selecting the node again | Fixed M7b-fix1 |
| C48 | The query editor had no list type: a query's `filter` and `order` could not be entered, and editing any other property saved existing ones as text | Fixed M7b-fix1 |
| C49 | The theme importer refused a bare `0` length that the checker accepted, so `mcms_seed load` failed for the demo's `blog` and `minimal` bundles and the built-in `baseline-minimal` and `baseline-portfolio`; no test loaded the demo bundles | Fixed M7b-fix2 |
| C50 | On PostgreSQL, site search returned pages matching only some of the words ("tall lions" found a page about tall giraffes): results were filtered by rank > 0 instead of by the full-text match | Fixed M7b-fix3 |
| C51 | After an upgrade, browsers kept cached editor scripts and styles (the development server sends no cache headers; ES modules are not refreshed by a reload). A cached `picker.js` with the new `picker.html` requested `…/undefined`, so the file picker showed no files and refused uploads. Editor assets and modules now carry a content version (`?v=`, an import map) | Fixed M7b-fix4 |
| C52 | The file picker's errors (a refused upload, a failed request) went only to the browser console; the picker now shows them | Fixed M7b-fix4 |
| C53 | Picker uploads read the CSRF token only from the cookie, so they failed with `CSRF_COOKIE_HTTPONLY` or `CSRF_USE_SESSIONS`; `picker.html` now carries the token | Fixed M7b-fix4 |
| C55 | A deleted or changed redirect kept redirecting in browsers that had followed it: 301 responses had no cache lifetime, so browsers kept them indefinitely. MCMS's 301s now send `Cache-Control: max-age=3600` | Fixed M7b-fix6 |
| C56 | The page editor never showed a page's layout: choosing one only stored it for the next save, and the canvas showed the page alone. The selector also showed *None* for a page with a layout (its value was set before its options existed), and *None* sent the text `null`, which the server refused as an unknown layout. Choosing a layout now saves at once and the canvas shows the page inside it (the layout's elements are not selectable); the layout editor no longer shows **Select Layout** and **Publish** | Fixed M7b-fix7 |
| C57 | An element's own style rendered only its `properties`: its `states` and `responsive` parts were silently dropped (an inline `style` attribute cannot hold them), and element styles were never checked when saved. A style with states or responsive rules is now compiled to rules for the element's id in one `<style data-mcms-element-styles>` element; element styles are checked like theme styles when saved and when rendered; state names are limited to `STATES` (themes too). The Style box is now a style editor with collapsible Properties, States and Responsive sections | Fixed M7b-fix8 |
| C58 | Choosing a data context Type for an element without one saved nothing else: the panel's handlers wrote the Source, Context and query to the data context it was drawn with (none), so the first Source chosen was lost and the renderer looked up a source named `''` ("'' is not registered"). Handlers now use the element's current data context; a context without a source or a name loads nothing | Fixed M7b-fix9 |
| C59 | A *required* data context whose query failed (rather than finding nothing) only logged a warning, and the page answered 200 without its data (`/dests/Nowhere/`). It is now a 404 too, and the failure is still reported | Fixed M7b-fix9 |
| C60 | The canvas of a page per record (`/dests/<title>/`) was empty: the editor has no URL to look the record up with. The canvas now shows the source's first record | Fixed M7b-fix9 |
| C61 | A missing page answered with Django's plain 404 page. MCMS now renders a 404 page in the site's theme: the page chosen as the site's **404 page** in Site settings, or a default "Page not found" page. It is rendered at the requested address with status 404 (not a redirect); `handler404 = "mcms.views.not_found"` uses it for other missing URLs | Fixed M7b-fix9 |
| C62 | The data context's query had to be typed as an object (property name, type, value). It now has a button for each part MCMS knows (lookup, required, filter, order, limit, pagination), each with the right inputs; other properties stay editable below. A *Context* source is chosen from what the ancestors load; an *Internal* source from the registered sources | Fixed M7b-fix9 |
| C63 | **Insert data** offered nothing for elements under a *Context* data context (their records' fields were unknown), nor the page's URL parameters. It now lists the fields of the records a Context source reads and `--url.<name>--` for each path parameter. A navigation button's `data-key` offers the page's pagination keys instead | Fixed M7b-fix9 |
| C64 | Number fields (`data-total`) were `type=number` inputs, so a data expression could not be entered. They now take a number or a `--expression--` (with **Insert data**); anything else is outlined and not saved | Fixed M7b-fix9 |
| C65 | **Publish** was shown (disabled or not) whatever the page's state; it is now shown only when the draft differs from the published version (`PageRepository.has_unpublished_changes`) | Fixed M7b-fix9 |
| C66 | The Components tab had no search and listed components in registration order. It now has a search field (components and templates) and lists both alphabetically | Fixed M7b-fix9 |
| C67 | A filter condition's and a sort field's lists shared one line in the narrow Properties panel and were too small to read. Each control now has a line of its own, full width | Fixed M7b-fix10 |
| C68 | Adding a key under **Other properties** emptied the element's data on the canvas: MCMS's queries refused any key they did not know, so the data context failed. Unknown keys are now ignored by MCMS's queries (kept for a project's own resolver) and reported in the editor as `render.query_keys_ignored` | Fixed M7b-fix10 |
| C69 | A layout's content node could only be made by ticking `layout-content` on a Primary or an *Empty* (which the Components panel does not offer), new layouts started without one, and a layout could be saved without one. New layouts start with a **Page content** node; the template **Layout Data Content** (layout editor only) adds one; `LayoutManager.create_new`/`update` and the layout editor refuse a layout without one | Fixed M7b-fix10 |
| C70 | A page whose layout had no content node answered with an error page (`LayoutManagerError`). A layout problem never stops a page now: the page is rendered on its own and `render.layout_unusable` is logged | Fixed M7b-fix10 |
| C71 | The theme list did not show which theme is active, and ticking **Active** on a theme left the others active (the first one found was used). The list now has **Active (default)** and **Chosen by sites** columns, and saving a theme with Active ticked makes it the only active theme | Fixed M7b-fix11 |
| C72 | Typing a colour token in the theme editor sent each half-typed value (`#C2410`); the server put it into the working copy, so every later request (which sends the working copy back) failed with "The theme is not valid", even for a valid colour or one from the picker. Token values are now checked before they change the working copy (422 naming the token), the editor sends a colour only once it is one, and the picker no longer puts the old value back | Fixed M7b-fix11 |
| C73 | The theme editor previewed on the most recently created page only. It now previews on a sample page (every component in every variant, no layout, built from the component registry) or on any page of the sites the user may edit, chosen in **Preview on** without losing unsaved changes | Fixed M7b-fix11 |
| C74 | The properties panels had no search, and the theme editor listed tokens and style properties in stored order. Both panels now have a search that filters properties by name only (a token's name, a style property, a component field; Data Context always stays, and a shown property keeps its values), and the theme editor lists tokens and style properties alphabetically | Fixed M7b-fix12 |
| C75 | In the theme editor, a refused value (a style naming a token that does not exist) kept being sent: the editor wrote each change into its working copy before the server checked it, so every later request carried it and failed with the old value, even after the field was corrected. The server now refuses any theme operation that would leave the working copy invalid; the editor never changes the working copy itself (the panel edits a copy, additions are shown once the server has applied them, the panel and tree read the current working copy after undo); and a new, empty style is no longer dropped by the exporter | Fixed M7b-fix13 |
| C76 | Files refused in the admin's **Upload files** page (type, size) were not stored, but no reason was shown: the page displayed the errors of a field `file` that does not exist (the field is `upload`). The errors now show above the drop zone, each naming its file; a refused type's message names the file too | Fixed M7b-fix14 |
| C77 | Site search and the contact form did nothing on the public site: the bundled `mcms_form` plugin stopped every form submission and sent it in the background without showing anything, so a search box never opened the results page, and the contact form gave no feedback. The Contact Form template also posted to `#` (the page, which accepts no posts) and had no fields. `mcms_form` now leaves GET forms (and `data-mcms-form="native"`, and other targets) to the browser, asks handlers for JSON and shows their message in the form (cancelable events let a script do its own); the Contact Form posts name, e-mail and message to `/forms/store/`; new templates **Search Box** and **Search Results** | Fixed M7b-fix15 |
| C78 | Form protection and follow-up were incomplete: the honeypot was checked but never rendered (and was named `website`, so a real "website" field was dropped as spam); nothing limited repeated submissions; nobody was told of a submission; the admin list showed no submitted values. Every POST form now carries an off-screen trap `mcms_website`; `MCMS_FORMS_RATE_LIMIT` (5 per 10 minutes per visitor and site, in the cache) answers 429; accepted submissions are e-mailed to the site's **form notification e-mails** (Site settings, migration `mcms_sites.0003`) or `MCMS_FORMS_NOTIFY_EMAILS`; `mcms:form:submit` can be cancelled by plugin scripts (the documented hook for plugins, which cannot run server code); the submissions list shows the fields | Fixed M7b-fix16 |
| C79 | A plugin template whose values did not suit its components (a missing required value, an unknown component) passed the package checks and then could not be added in the editor. The checks now validate each template's values against the installed components | Fixed M7b-fix17 |

### Robustness and production

| ID | Issue | Milestone |
| --- | --- | --- |
| R1–R6 | One bad node stops the page; renderer and editor errors not contained; failed operations still saved | Fixed M2 |
| R7–R8 | Plugin, layout and demo loading hide every error | Fixed M1a |
| P1 | Event collectors shared by all users and never cleared | Fixed M2 |
| P2 | Layouts and plugins cached per process | Layouts fixed M1a; plugins fixed M6a |
| P3 | Runtime writes to the database on start-up; plugins copy files into the package | Database part fixed M1a; files fixed M6a |
| P4 | Theme CSS compiled on every request | M3 |
| P5 | No catch-all page route; missing pages give a 500 | 404 fixed M1a; route M3b |
| P6 | `demotest` view writes a file on every request | Fixed M1a (view removed) |
| P7 | Demo settings hold a committed secret key and `DEBUG = True` | Fixed M1a |

### Introduced or found during the overhaul

| ID | Issue | Milestone |
| --- | --- | --- |
| O1 | Temporary: the demo app keeps the label `mcms` because the framework looks the runtime up by that label | Fixed M1a |
| O2 | `tests/files/test_files_file_manager.py` gives `tmp_path` a default value, so pytest does not supply a temporary folder and files are written next to the test | Fixed M1a |
| O3 | `uv.lock` must be regenerated after M0 (`uv sync` does this) | M0 |
| O4 | Fixed: sorting imports in M0 reordered `__init__.py` files and caused circular imports in `mcms.design` and `mcms.data` | M0 |
| O5 | `mcms.content.adapters.django` (builders from MCMS fields to Django model fields) was used by nothing and went against ADR-005 | Removed M7b-fix1 |
| O6 | The **MCMS Plugins › Plugins** list shows only installed plugins (database records), not the bundled `mcms_form`, `mcms_navigation` and `mcms_popup`, which are always on; `TESTS.md` 11.1 expects them listed | Fixed M7b-fix17: a read-only "Bundled plugins" table above the installed plugins |
| O7 | On Postgres, JSON fields are stored as `jsonb`, which does not keep the order of keys: a stored theme comes back with its styles, effects, animations and style properties in another order than its file. Exports are the same data in another order (a test compared text and failed in CI). CSS rules follow that order, so two theme styles on one element that set the same property may resolve differently on Postgres than on SQLite | Test fixed M11-fix1; fixed M12a (`OrderedJSONField`); themes stored on Postgres before are put back in order by importing them again from their file |
| O8 | Django 2028 will need `settings.MAILERS` to send e-mail (`RemovedInDjango2028Warning` from form e-mails in the tests) | Before 1.0.0 (M16 at the latest) |

---

## Conventions

### Python

- **Typing.** Every function, method and module-level value has type hints. mypy
  runs in strict mode with the Django plugin. Use `from __future__ import annotations`.
- **Docstrings.** Every public module, class, function and method has a NumPy-style
  docstring (summary line; then `Parameters`, `Returns`, `Raises` where they apply),
  matching the existing code.
- **Comments** explain *why*, not *what*: the reason for a choice, a constraint, or a
  link to the ADR it implements. Do not restate the code.
- **Errors.** Framework errors inherit from `mcms.core.exceptions.MCMSError`
  (ADR-004). Never `except Exception: pass`; catch the narrowest exception, and
  record or re-raise it.
- **Layers.** Import only from your own layer or lower ones (see Sub-packages).
- **Imports inside `mcms`.** Import a name from the module that defines it
  (`from mcms.design.styles.style import Style`), never through a package
  `__init__.py` that re-exports it (`from mcms.design import Style`). Re-exports are
  for users of the package; inside it they cause circular imports whenever the
  `__init__.py` order changes. `tests/test_import_rules.py` enforces this.
- **Names.** Django app labels are `mcms_<name>` and never change. Static files and
  templates sit under a folder named after the label.
- **Settings.** MCMS settings start with `MCMS_` and are read through
  `mcms.core.settings`.

### Tests

- Tests for `mcms.<name>` live in `tests/<name>/`, in files named
  `test_<name>_<topic>.py`.
- Every public function and class has tests, including the failure cases.
- Tests that touch the database use `@pytest.mark.django_db`.
- Use pytest's `tmp_path` for files. Tests never use the network.
- The suite must pass on SQLite and Postgres.

### JavaScript (editor)

- Native ES modules, loaded with `<script type="module">`; no build step and no npm
  packages at runtime.
- Each file starts with `// @ts-check` and uses JSDoc for types.
- No new globals. Modules export what they share.
- Tests use Node's built-in runner (`node --test tests/editor/js/*.test.mjs`).
- `core/` holds code without the DOM, so it can be tested in Node.
- `shared/` holds DOM code used by both editors.
- Plugin editor scripts load with `defer` after the editor and use only
  `window.MCMS_EDITOR`, `window.MCMS_THEME_EDITOR`, `window.ObjectEditor` and
  `window.MCMSEventConsole`.

### Typing and linting ratchets

Since M7a every sub-package of `mcms` is fully typed (mypy strict) and
documented (`D1`). The only exceptions left in `pyproject.toml` are Django's
generated migrations (mypy) and a few rules in tests and the demo (fixtures in
argument defaults, unordered test models), which are deliberate.

New code must pass with no exceptions.

### Commits

Use short, imperative commit messages that name the sub-package, for example
`render: contain errors per node`. One milestone delivery is one commit on the
`dev` branch unless agreed otherwise.

---

## Checks and CI

`uv run python scripts/check.py` runs, in order:

| Check | Command |
| --- | --- |
| lint | `ruff check src tests mcms-demo scripts` |
| format | `ruff format --check src tests mcms-demo scripts` |
| types | `mypy` (configured in `pyproject.toml`) |
| migrations | `django makemigrations --check --dry-run` (a model changed without a migration) |
| tests | `pytest` (SQLite) |
| js | `node --test tests/editor/js` (skipped until there are JavaScript tests) |
| docs | `sphinx -W --keep-going -b html docs docs/_build/html` (skipped until the `docs` group is installed) |

The automated checks do not replace using MCMS in a browser:
[TESTS.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/TESTS.md) lists the manual tests of the admin, the editors and
the public site, to run before every release and after changes to the UI.

Options: `--postgres` also runs the tests on Postgres; `--only tests` runs one
check. The full output goes to `check-report.txt`.

The documentation site is built by the `docs` check once its tools are
installed:

```bash
uv sync --all-packages --all-extras --group docs
uv run python scripts/check.py --only docs   # or the whole run
```

Open `docs/_build/html/index.html` in a browser to read the build. Any
Sphinx warning fails the check: a link to a page or `#anchor` that does not
exist, a page in no table of contents, a code block whose language does not
match its text, a heading that skips a level. Mermaid diagrams are drawn in
the browser, so look at the pages you changed.

To fix formatting and safe lint issues automatically:

```bash
uv run ruff format src tests mcms-demo scripts
uv run ruff check --fix src tests mcms-demo scripts
```

GitHub Actions (`.github/workflows/ci.yml`) runs the same checks on every push to
`main` or `dev` and on every pull request, with tests on Python 3.13 and 3.14,
each on SQLite and Postgres 17. It also builds the wheel and checks it contains the
static files and bundled plugins. `.github/workflows/docs.yml` builds the
documentation site on every push and pull request, with warnings as errors.

---

## Migrations

Migrations are created through the demo project, using the app **label**:

```bash
cd mcms-demo
uv run python manage.py makemigrations mcms_pages
uv run python manage.py migrate
```

Model code must work on every database Django supports: use `JSONField` rather
than Postgres-only fields, and keep raw SQL out of the framework.

---

## Releasing

Releases are built and published by GitHub Actions (`.github/workflows/release.yml`)
with PyPI's **Trusted Publishing**: PyPI trusts that workflow, so no password or
API token is stored anywhere. Every build is tested as a user gets it
(`scripts/smoke_test_wheel.py`: the wheel installed in a new environment and a
new project made with *Getting started*) before anything is published.

The documentation site (<https://7th-pixel-studio.github.io/django-mcms/>)
is published by `.github/workflows/docs.yml` to the `gh-pages` branch:
`dev/` on every push to `main`, and each release's own folder when the
release workflow calls it. `scripts/publish_docs.py` keeps every version,
copies the newest release to `latest/`, writes the version menu's list
(`switcher.json`) and sends the site's root to `latest/` (to `dev/` until
the first release with a site).

### One-time setup

1. **PyPI.** Signed in to <https://pypi.org>, go to **Your account › Publishing**
   and add a *pending* trusted publisher (the project does not exist yet; the
   first upload creates it):
   - PyPI project name: `django-mcms`
   - Owner: `7th-Pixel-Studio`, repository: `django-mcms`
   - Workflow name: `release.yml`, environment name: `pypi`
2. **TestPyPI.** The same on <https://test.pypi.org> (a separate account),
   with environment name `testpypi`.
3. **GitHub.** In the repository, **Settings › Environments**: create `pypi`
   and `testpypi`. For `pypi`, add yourself under **Required reviewers**, so
   every release waits for your approval, and under **Deployment branches and
   tags** allow only tags `v*`.
4. Check that `django-mcms` is still free on PyPI (<https://pypi.org/project/django-mcms/>
   says "Not Found"). (Done for 0.1.0.)
5. **GitHub Pages** (added in M11). After the docs workflow has run once on
   `main` (it creates the `gh-pages` branch), in the repository's
   **Settings › Pages** set **Source** to *Deploy from a branch*, branch
   `gh-pages`, folder `/ (root)`, and save. The site appears at
   <https://7th-pixel-studio.github.io/django-mcms/> a minute later. If
   **Settings › Actions › General › Workflow permissions** is set to
   read-only, the docs workflow still works: it asks for `contents: write`
   itself.

### Each release

1. **Tests.** The manual tests in [TESTS.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/TESTS.md) passed on the code
   being released (all sections), and CI is green on `main`, including the
   **Package** job.
2. **Version.** Set it in `pyproject.toml` and in `src/mcms/__init__.py`
   (`__version__`); the workflow refuses a tag that does not match both.
3. **Changelog.** Rename `## [Unreleased]` in `CHANGELOG.md` to
   `## [0.1.0] - YYYY-MM-DD` (today's date) and start a new empty
   `## [Unreleased]` above it.
4. **Locally.** `uv run python scripts/check.py` and
   `uv run python scripts/smoke_test_wheel.py`: both pass.
5. **Merge** to `main` (pull request, CI green).
6. **Dry run on TestPyPI.** On GitHub, **Actions › Release › Run workflow**
   on `main`, with a pre-release version that TestPyPI has never seen:
   `0.1.0rc1`, then `0.1.0rc2` for a second try, and so on. (The version is
   changed for that build only; nothing is committed.) When it is done, in an
   empty folder:

   ```bash
   uv venv --python 3.13 && source .venv/bin/activate
   uv pip install --index-url https://test.pypi.org/simple/ \
       --extra-index-url https://pypi.org/simple/ --index-strategy unsafe-best-match \
       django-mcms==0.1.0rc1
   python -c "import mcms; print(mcms.__version__)"
   ```

   and look at <https://test.pypi.org/project/django-mcms/>: the description
   (README), links, licence and classifiers.
7. **Release.** Tag the merged commit and push the tag:

   ```bash
   git checkout main && git pull
   git tag -a v0.1.0 -m "django-mcms 0.1.0"
   git push origin v0.1.0
   ```

   The workflow checks the versions, builds, tests the package in a new
   project, waits for your approval (the `pypi` environment), publishes to
   PyPI, creates the GitHub release with the built files and publishes the
   documentation for that version (it becomes `latest/`).
8. **After.** In a new folder, `pip install django-mcms` and follow
   [Getting started](docs/Guides/01-Getting-started.md) once more. Check the
   page <https://pypi.org/project/django-mcms/>, and that
   <https://7th-pixel-studio.github.io/django-mcms/> opens the new version
   with it in the version menu. If the docs job failed, fix it on `main`
   and run **Actions › Docs › Run workflow** on the tag, with the version
   (`0.2.0`): it publishes that version again.

A file name can never be uploaded twice, on PyPI or TestPyPI, **not even after
it was deleted** ("This filename was previously used by a file that has since
been deleted"). So never upload to PyPI by hand to try something: use
TestPyPI pre-release versions. If a version was ever uploaded to PyPI and
deleted, the release must use the next version. A broken release is fixed with a new
patch release (`0.1.1`); if it is harmful, *yank* it on PyPI (installers
then skip it unless asked for that exact version).

Version numbers follow Semantic Versioning. Before 1.0.0, a minor version may
contain breaking changes; they are always listed in the changelog.

---

## Adding a sub-package

```bash
uv run python scripts/new_subpackage.py search "Site search"
```

This creates the app, a first test and a docs page. Then add the app to
`INSTALLED_APPS` in `tests/settings.py` and `mcms-demo/mcms_demo/settings.py`, add a
row to the Sub-packages table above, and place it in a layer in
`docs/Architecture/04-Package-Architecture.md`.
