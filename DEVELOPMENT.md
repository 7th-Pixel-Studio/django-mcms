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
uv run python manage.py runserver
```

Then open <http://localhost:8000/admin/> and <http://localhost:8000/demo/>.

> Until milestone M1, the demo loads its sample data automatically the first time
> the site runs. M1 replaces this with the optional `mcms_seed` command.

To try the demo on Postgres instead, set `MCMS_DEMO_DATABASE=postgres` and the
`POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` (and optionally `POSTGRES_HOST`,
`POSTGRES_PORT`) environment variables, for example in `mcms-demo/.env`.

---

## Repository map

```text
src/mcms/        the django-mcms distribution; one sub-package per capability
tests/           tests, one folder per sub-package; tests/settings.py for the suite
mcms-demo/       demo application (never published)
docs/            architecture, design records (ADRs), sub-package pages, guides
scripts/         check.py (run all checks), new_subpackage.py
.github/         CI and release workflows
```

The full layout and its rules are in
[docs/Architecture/03-Repository-Structure.md](docs/Architecture/03-Repository-Structure.md).

---

## Sub-packages

Each sub-package is a Django app, labelled `mcms_<name>`. A sub-package imports only
from its own layer or lower layers.

| Sub-package | Layer | Responsible for | Docs |
| --- | --- | --- | --- |
| `mcms.core` | Foundation | Registries, settings, events, the exception hierarchy | [core](docs/Packages/core.md) |
| `mcms.content` | Foundation | Field definitions layered on Django model fields | [content](docs/Packages/content.md) |
| `mcms.design` | Foundation | Themes, design tokens, styles, CSS compiler | [design](docs/Packages/design.md) |
| `mcms.components` | Presentation | The component library (about 80 components) | [components](docs/Packages/components.md) |
| `mcms.data` | Presentation | Data sources, data contexts, `--expression--` binding | [data](docs/Packages/data.md) |
| `mcms.render` | Presentation | The render tree and HTML renderer | [render](docs/Packages/render.md) |
| `mcms.templates` | Capability | Reusable section templates | [templates](docs/Packages/templates.md) |
| `mcms.layouts` | Capability | Shared page layouts | [layouts](docs/Packages/layouts.md) |
| `mcms.pages` | Capability | Pages, versions and publishing | [pages](docs/Packages/pages.md) |
| `mcms.files` | Capability | Media files and storage | [files](docs/Packages/files.md) |
| `mcms.plugins` | Capability | Declarative plugins and the bundled plugins | [plugins](docs/Packages/plugins.md) |
| `mcms.editor` | Interaction | The visual page, layout and theme editors | [editor](docs/Packages/editor.md) |

The layers are defined in
[docs/Architecture/04-Package-Architecture.md](docs/Architecture/04-Package-Architecture.md).

---

## How work is organised

The project is being overhauled in milestones (M0 to M7). Each milestone:

1. is built on the `overhaul` branch;
2. is delivered as a zip of the **complete** project, with a note listing what
   changed and any files to delete;
3. is unpacked over the branch (everything except `.git`) and committed, so Git
   shows exactly what changed;
4. is checked by running `uv run python scripts/check.py` and sharing the summary
   (or `check-report.txt` when something fails);
5. is marked done in the tracker below once the checks pass.

**Local changes.** If you change something yourself between deliveries, share the
changed file or the `git diff` before the next milestone starts, so it is carried
forward rather than overwritten.

---

## Milestone tracker

Status values: Not started · In progress · Delivered (awaiting checks) · Done.

| # | Milestone | Status |
| --- | --- | --- |
| M0 | Restructure into one `mcms` package, tooling, check script, CI, this file | Delivered (awaiting checks) |
| M1 | Security fixes, the `mcms` runtime, sites and editor permissions, seed data, demo | Not started |
| M2 | Renderer error handling, events per request, editor endpoint wrapper | Not started |
| M3 | Data layer, public pages, full HTML documents, SEO fields, redirects, sitemap, search, forms | Not started |
| M4 | Amended ADR-008, shared role tokens, variants, theme checker, six baseline themes | Not started |
| M5 | Editor JavaScript split into ES modules, then editor usability improvements | Not started |
| M6 | Plugin store, GitHub sources, ZIP upload with warning and safety checks | Not started |
| M7 | Guides, API reference, all docs current, first PyPI release | Not started |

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
- [ ] Checks pass on your machine

### M1: Security, runtime, sites and seeds

- [ ] Security fixes S1–S7 (see [Known issues](#known-issues))
- [ ] `mcms` becomes the runtime app (label `mcms`): renderer, managers, `get_runtime()`
- [ ] No database writes or file copies on start-up
- [ ] Sites: pages, layouts, redirects belong to a site; themes, plugins, media shared
- [ ] "MCMS Editors" group created by a migration; editors assigned per site
- [ ] Seed bundles and `mcms_seed list|load`; demo data becomes a seed
- [ ] Demo app label back to `mcms_demo`; settings read secrets from the environment
- [ ] Migrations reset to a clean `0001_initial` per sub-package
- [ ] Tests for every change; `mcms.core` and `mcms.pages` fully typed

### M2: Rendering that keeps going

- [ ] Error boundary per node; visible placeholder in the editor, empty on the public site
- [ ] Validation collects problems instead of stopping the page
- [ ] One event collector per request; richer events with error codes and ids
- [ ] `@editor_endpoint` wrapper: editor permission check, JSON parsing, consistent JSON responses
- [ ] Validate operations before saving
- [ ] `mcms.render` and `mcms.editor` (Python) fully typed and tested

### M3: Data and website basics

- [ ] Data source registry with field allow-lists
- [ ] Query schema: filter, order, limit, single-record lookup
- [ ] Expression fixes C1–C8; HTML escaping of all data
- [ ] Page paths with parameters (`/blog/<slug>/`) and `--url.slug--`
- [ ] Public page route (404 when missing), full HTML documents, `<html lang>`
- [ ] Page titles and meta descriptions; redirects (automatic on path change); sitemap
- [ ] Site search (Postgres full-text when available)
- [ ] Form handler registry
- [ ] `mcms.data`, `mcms.pages` fully typed and tested

### M4: Design system

- [ ] ADR-008 amended: shared role tokens, `clamp()` allowed, eight-digit hex for transparency
- [ ] About 46 role tokens; component variants
- [ ] Theme validation enforced on import; `mcms_theme check` command
- [ ] Animations compiled; custom breakpoints
- [ ] Six baseline themes as seed bundles (Business, Editorial, Portfolio, Product, Community, Minimal)
- [ ] "Do not translate" option on components
- [ ] `mcms.design` and `mcms.components` fully typed and tested

### M5: Editor

- [ ] JavaScript split into ES modules (`core/`, `shared/`, `page/`, `theme/`, `widgets/`), behaviour unchanged
- [ ] JSDoc types with `// @ts-check`; Node tests for non-DOM modules
- [ ] Save queue, saving indicator, leave warning, undo/redo, duplicate/copy/paste
- [ ] In-place canvas updates, inline text editing, breadcrumbs, data and token pickers, shortcuts
- [ ] Render tree panel unchanged

### M6: Plugins

- [ ] Plugin store index in `7th-Pixel-Studio/mcms-plugin-store`; install pinned commits
- [ ] Updates and rollback
- [ ] ZIP upload for superusers, with an at-your-own-risk warning
- [ ] Install checks: allowed file types, no code, size limits, manifest schema
- [ ] Unreviewed plugins cannot ship editor scripts unless a superuser allows it
- [ ] Plugin templates registered and plugin CSS loaded; files stored outside the package
- [ ] `mcms.plugins` fully typed and tested

### M7: Documentation and first release

- [ ] Guides: installation, components, themes, data sources, plugins, deployment
- [ ] API reference for every sub-package
- [ ] All architecture docs and ADRs consistent with the code
- [ ] mypy and ruff ratchet lists empty
- [ ] First release of `django-mcms` on PyPI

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
| 2026-12-16 | CI and releases through GitHub Actions; PyPI trusted publishing | `.github/workflows/` |

---

## Known issues

Found in the review of 16 December 2026. Each is fixed in the milestone shown.

### Security (M1)

| ID | Issue |
| --- | --- |
| S1 | Editor operation endpoints have no login or permission check |
| S2 | File picker list and upload have no login check; file type trusted from the browser |
| S3 | Data values inserted into pages without HTML escaping |
| S4 | Attribute values not escaped; some written without quotes |
| S5 | Expressions can read any attribute, including Python internals |
| S6 | JSON data sources can open any file on the server |
| S7 | Renderer stores the request's CSRF token on a shared object |

### Wrong results

| ID | Issue | Milestone |
| --- | --- | --- |
| C1–C3 | Expression parsing: single inline expressions and dot-less names not resolved; ordinary text misread | M3 |
| C4 | Binding a link `href` to data fails validation and stops the page | M3 |
| C5–C6 | Database pagination reads the wrong URL parameter; queries have no ordering | M3 |
| C7–C8 | Unknown data context type and `get_page` error handling | M3 |
| C9–C10 | Theme editor preview renders a `Page` as a tree; previews use the start-up theme | M2 |
| C11 | `Page.clone()` drops the layout | M1 |
| C12–C13 | Adding a layout in the admin crashes; `LayoutManager.create_new` shares a default tree | M1 |
| C14 | Page editor: selected layout stored under the wrong key; `initializeCanvas` defined twice | M5 |
| C15–C16 | Animations not compiled; custom breakpoints ignored and `sm`/`md` overlap | M4 |

### Robustness and production

| ID | Issue | Milestone |
| --- | --- | --- |
| R1–R6 | One bad node stops the page; renderer and editor errors not contained | M2 |
| R7–R8 | Plugin, layout and demo loading hide every error | M1 |
| P1 | Event collectors shared by all users and never cleared | M2 |
| P2 | Layouts and plugins cached per process | M1 |
| P3 | Runtime writes to the database on start-up; plugins copy files into the package | M1, M6 |
| P4 | Theme CSS compiled on every request | M3 |
| P5 | No catch-all page route; missing pages give a 500 | M3 |
| P6 | `demotest` view writes a file on every request | M1 |
| P7 | Demo settings hold a committed secret key and `DEBUG = True` | M1 |

### Introduced or found during the overhaul

| ID | Issue | Milestone |
| --- | --- | --- |
| O1 | Temporary: the demo app keeps the label `mcms` because the framework looks the runtime up by that label | M1 |
| O2 | `tests/files/test_files_file_manager.py` gives `tmp_path` a default value, so pytest does not supply a temporary folder and files are written next to the test | M1 |
| O3 | `uv.lock` must be regenerated after M0 (`uv sync` does this) | M0 |
| O4 | Fixed: sorting imports in M0 reordered `__init__.py` files and caused circular imports in `mcms.design` and `mcms.data` | M0 |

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
- Tests use Node's built-in runner (`node --test tests/editor/js`).

### Typing and linting ratchets

The code inherited from before the overhaul does not yet meet the full rules, so
two lists in `pyproject.toml` record the exceptions:

- `[[tool.mypy.overrides]]` lists the sub-packages not yet fully typed.
- `[tool.ruff.lint.per-file-ignores]` lists the existing lint findings per file.

New code must pass with no exceptions. When a milestone rewrites a sub-package or
file, it removes that entry. Both lists must be empty before the first release.

### Commits

Use short, imperative commit messages that name the sub-package, for example
`render: contain errors per node`. One milestone delivery is one commit on the
`overhaul` branch unless agreed otherwise.

---

## Checks and CI

`uv run python scripts/check.py` runs, in order:

| Check | Command |
| --- | --- |
| lint | `ruff check src tests mcms-demo scripts` |
| format | `ruff format --check src tests mcms-demo scripts` |
| types | `mypy` (configured in `pyproject.toml`) |
| tests | `pytest` (SQLite) |
| js | `node --test tests/editor/js` (skipped until there are JavaScript tests) |

Options: `--postgres` also runs the tests on Postgres; `--only tests` runs one
check. The full output goes to `check-report.txt`.

To fix formatting and safe lint issues automatically:

```bash
uv run ruff format src tests mcms-demo scripts
uv run ruff check --fix src tests mcms-demo scripts
```

GitHub Actions (`.github/workflows/ci.yml`) runs the same checks on every push to
`main` or `overhaul` and on every pull request, with tests on Python 3.13 and 3.14,
each on SQLite and Postgres 17. It also builds the wheel and checks it contains the
static files and bundled plugins.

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

### One-time setup

1. On PyPI, add a **trusted publisher** (Account settings → Publishing) for
   project `django-mcms`, owner `7th-Pixel-Studio`, repository `django-mcms`,
   workflow `release.yml`, environment `pypi`.
2. In the GitHub repository, create an environment named `pypi` (Settings →
   Environments). Optionally require approval before each release.

### Each release

1. Update the version in `pyproject.toml` and in `src/mcms/__init__.py`.
2. Move the "Unreleased" entries in `CHANGELOG.md` under the new version and date.
3. Commit, then tag and push: `git tag v0.2.0 && git push origin v0.2.0`.
4. The release workflow checks that the tag matches the version, builds, publishes
   to PyPI and creates a GitHub release with generated notes.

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
