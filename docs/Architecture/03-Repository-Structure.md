# Repository Structure

**Project:** django-mcms

**Documentation Version:** 0.3.0

**Status:** Accepted

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document describes how the django-mcms repository is organised. The decision
behind this layout is recorded in [ADR-016](Architecture-Decision-Records/ADR-016-Single-Distribution.md).

---

# Overview

The repository holds one published distribution, `django-mcms`, and one
unpublished demo application, managed together as a uv workspace.

```text
django-mcms/
├── src/mcms/                 the django-mcms distribution
│   ├── __init__.py           version and package overview
│   ├── py.typed              marks the package as typed (PEP 561)
│   ├── core/                 1. Foundation
│   ├── content/              2. Building blocks
│   ├── data/
│   ├── design/
│   ├── sites/
│   ├── files/
│   ├── components/           3. Presentation
│   ├── render/
│   ├── templates/            4. Features
│   ├── layouts/
│   ├── pages/
│   ├── sections/             shared sections (placed in pages and layouts)
│   ├── menus/                menus: links to pages and addresses, per site
│   ├── plugins/
│   │   └── bundled/          plugins that ship with MCMS
│   ├── apps.py, runtime.py,  5. Runtime: get_runtime(), public views and URLs
│   │   views.py, urls.py
│   ├── editor/               6. Tools: the visual editors
│   ├── seeds/                seed bundle format, loader, built-in bundles
│   ├── management/           manage.py commands (mcms_seed, mcms_theme,
│   │                         mcms_reindex, mcms_plugins)
│   └── installed_apps.py     MCMS_APPS for INSTALLED_APPS
├── tests/
│   ├── settings.py           settings for the test suite (SQLite by default)
│   ├── urls.py
│   └── <sub-package>/        one folder per sub-package
├── mcms-demo/                demo application (workspace member, never published)
│   ├── manage.py
│   ├── pyproject.toml
│   ├── seeds/                demo content as seed bundles (demo, minimal, blog, tech)
│   └── mcms_demo/
├── docs/
│   ├── Architecture/         vision, principles, structure, design records
│   ├── Guides/               how-to guides
│   ├── API/                  public API reference
│   ├── Packages/             one page per sub-package
│   ├── Glossary.md
│   ├── index.md              the documentation site's home and contents
│   └── conf.py, _static/     the site's Sphinx configuration and styles
├── scripts/
│   ├── check.py              runs every check and writes check-report.txt
│   ├── new_subpackage.py     creates a new sub-package skeleton
│   ├── publish_docs.py       adds a documentation build to the gh-pages site
│   └── reset_migrations.py   regenerates every 0001_initial (used once, in M1b)
├── .github/
│   ├── workflows/ci.yml      lint, types, tests (SQLite and Postgres), build
│   ├── workflows/release.yml publish to PyPI on a version tag
│   ├── workflows/docs.yml    build the documentation site; publish to GitHub Pages
│   └── dependabot.yml
├── pyproject.toml            distribution metadata and tool configuration
├── DEVELOPMENT.md            how to work on the project; milestone tracker
├── CHANGELOG.md
├── TESTS.md                  manual tests in the browser (before every release)
├── README.md
└── LICENSE
```

---

# src/mcms/

All framework code lives here. Each sub-package is a Django app:

- `AppConfig.name` is the dotted path, for example `mcms.pages`.
- `AppConfig.label` is `mcms_<name>`, for example `mcms_pages`. Labels never change,
  because database table names and migrations depend on them.

Sub-packages follow the layers in [Package Architecture](04-Package-Architecture.md):
a sub-package imports only from its own layer or lower layers.

Static files and templates of a sub-package are namespaced by its label, for
example `mcms/editor/static/mcms_editor/` and `mcms/editor/templates/mcms_editor/`.

---

# tests/

Tests are outside the package so they are not installed with it. `tests/<name>/`
holds the tests for `mcms.<name>`. The suite runs with `tests/settings.py`, which
installs every MCMS app and nothing from the demo.

---

# mcms-demo/

A small Django project that shows MCMS working. It uses SQLite so it runs with no
database setup. It is a workspace member so that it always uses the code in
`src/mcms/`, and it is never published.

---

# docs/

- `Architecture/` holds the overview documents and the Architecture Decision
  Records. ADRs are the authority for architectural decisions.
- `Packages/` describes each sub-package.
- `Guides/` explains tasks; `API/` lists what projects may rely on.

---

# Rules

- New framework code goes in an existing sub-package or a new one created with
  `scripts/new_subpackage.py`.
- Every sub-package has tests in `tests/<name>/`, a page in `docs/Packages/`,
  and a layer (`tests/test_layers.py` checks the imports).
- Nothing in `src/mcms/` imports from `mcms-demo/` or `tests/`.
- Files the framework writes while running (uploads, installed plugins, caches)
  never go inside `src/mcms/`.
