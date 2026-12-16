# Repository Structure

**Project:** django-mcms

**Documentation Version:** 0.2.0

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
│   ├── core/                 Foundation layer
│   ├── content/
│   ├── design/
│   ├── components/           Presentation layer
│   ├── data/
│   ├── render/
│   ├── templates/            Capability layer
│   ├── sites/                sites, per-site theme and editors
│   ├── layouts/
│   ├── pages/
│   ├── files/
│   ├── plugins/
│   │   └── bundled/          plugins that ship with MCMS
│   ├── editor/               Interaction layer
│   ├── seeds/                seed bundle format, loader, built-in bundles
│   ├── management/           manage.py commands (mcms_seed)
│   ├── apps.py, runtime.py   the runtime app: get_runtime()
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
│   ├── Packages/             one page per sub-package
│   ├── API/                  public API reference
│   └── Guides/               how-to guides
├── scripts/
│   ├── check.py              runs every check and writes check-report.txt
│   ├── new_subpackage.py     creates a new sub-package skeleton
│   └── reset_migrations.py   regenerates every 0001_initial (used once, in M1b)
├── .github/
│   ├── workflows/ci.yml      lint, types, tests (SQLite and Postgres), build
│   ├── workflows/release.yml publish to PyPI on a version tag
│   └── dependabot.yml
├── pyproject.toml            distribution metadata and tool configuration
├── DEVELOPMENT.md            how to work on the project; milestone tracker
├── CHANGELOG.md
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
- `API/` and `Guides/` are filled in as the milestones complete (see DEVELOPMENT.md).

---

# Rules

- New framework code goes in an existing sub-package or a new one created with
  `scripts/new_subpackage.py`.
- Every sub-package has tests in `tests/<name>/` and a page in `docs/Packages/`.
- Nothing in `src/mcms/` imports from `mcms-demo/` or `tests/`.
- Files the framework writes while running (uploads, installed plugins, caches)
  never go inside `src/mcms/`.
