# Package Architecture

**Project:** django-mcms

**Documentation Version:** 0.4.0

**Status:** Accepted

**Applies To:** All Packages

**Author:** 7th Pixel Studio

---

# Purpose

This document defines how the sub-packages of `mcms` depend on each other.
The rule is enforced by `tests/test_layers.py`; change the two together.

---

# Layers

Every sub-package belongs to one layer. A package may import only from
packages in **lower** layers, and inside a layer only in the order shown
(left before right).

| Layer | Packages | Responsibility |
| --- | --- | --- |
| 1. Foundation | `core` | Exceptions, registries, events, settings, permissions, base models |
| 2. Building blocks | `content`, `data`, `design`, `sites`, `files` | Independent services: field types, data sources and expressions, themes, sites and editors, the file library |
| 3. Presentation | `components` → `render` | What elements exist, and turning a tree of them into HTML |
| 4. Features | `templates`, `layouts`, `pages` → `plugins`, `sections`, `menus` | What a website is made of: reusable trees, frames, pages; plugins add templates; shared sections are placed in pages and layouts; menus link to pages |
| 5. Runtime | `mcms` (top-level modules) | Wires everything together and serves the public site |
| 6. Tools | `editor`, `seeds` → `themestore` → `management` | The visual editors, starter content, the theme store, `manage.py` commands |

```text
 Tools          editor   seeds → themestore → management
                   │       │
 Runtime        mcms.runtime, views, urls
                   │
 Features       templates  layouts  pages → plugins  sections  menus
                   │
 Presentation   components → render
                   │
 Building       content  data  design  sites  files
 blocks            │
 Foundation     core
```

Dependencies flow downward only. Knowledge of a higher layer never reaches
a lower one: `render` knows nothing of pages, `pages` nothing of the
editor.

Each package's actual dependencies:

| Package | Imports from |
| --- | --- |
| `core` | — |
| `content`, `data`, `design`, `sites`, `files` | `core` |
| `components` | `core`, `content`, `data` |
| `render` | `core`, `content`, `data`, `design`, `files` (a type only), `components` |
| `templates` | `core`, `render` |
| `layouts` | `core`, `render`, `sites` |
| `pages` | `core`, `content`, `data`, `components`, `render`, `sites` |
| `plugins` | `core`, `templates` |
| `sections` | `core`, `components`, `render`, `sites`, `layouts`, `pages` |
| `menus` | `core`, `render`, `sites`, `pages` |
| runtime | `core`, `data`, `design`, `sites`, `files`, `components`, `render`, `layouts`, `pages`, `plugins`, `sections`, `menus` |
| `editor` | runtime, `core`, `data`, `design`, `sites`, `components`, `render`, `layouts`, `pages`, `sections`, `menus` |
| `seeds` | runtime, `core`, `design`, `render`, `sites`, `pages` |
| `themestore` | runtime, `core`, `design`, `render`, `sites`, `layouts`, `pages`, `plugins` (its store client and requirement rules) |
| `management` | runtime, `design`, `files`, `pages`, `plugins`, `sections`, `sites`, `seeds`, `themestore` |

---

# Why layers

- **Each part can be understood and tested on its own.** `render` can be
  tested with a tree and a registry, without a database or a page.
- **Changes stay local.** A change to the editor cannot break rendering; a
  change to rendering can break only what is above it, and its tests show
  it.
- **No import cycles.** Cycles between packages are impossible by
  construction.

---

# Communication

Packages communicate through the names their modules define, not through
re-exports in a package's `__init__.py` (`tests/test_import_rules.py`).
Lower layers offer extension points (registries, protocols) that higher
layers fill in: `render` asks a `ComponentLookup` for components, and the
runtime gives it the component registry.

What a project may rely on is the documented public API
([API reference](../API/README.md)); everything else is internal.

---

# Django apps

Each sub-package is a Django app:

- `AppConfig.name` is the dotted path (`mcms.pages`);
- `AppConfig.label` is `mcms_<name>` (`mcms_pages`), and never changes,
  because table names and migrations depend on it.

`mcms.installed_apps.MCMS_APPS` lists them lower layers first.

---

# One distribution

All sub-packages ship in one distribution, `django-mcms`, with one version
number ([ADR-016](Architecture-Decision-Records/ADR-016-Single-Distribution.md)).
Independence is kept in the code (the layer rule, separate tests in
`tests/<name>/`, a page each in `docs/Packages/`), not by installing
packages separately.

---

# Adding a package

Create it with `scripts/new_subpackage.py`, give it a layer here and a rank
in `tests/test_layers.py`, a page in `docs/Packages/`, and tests in
`tests/<name>/`. A new layer is added only when no existing layer fits.
