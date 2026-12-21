# API reference

What a project built on django-mcms may rely on: the names, options and
formats on these pages. The [Guides](../Guides/README.md) show how to use
them; the [package pages](../Packages/README.md) explain how each part works.

| Page | Covers |
| --- | --- |
| [Settings](settings.md) | Every `MCMS_*` setting, and the Django settings MCMS needs |
| [URLs](urls.md) | What to include in your URLconf; public URLs and editor endpoints |
| [Python](python.md) | Extension points: components, data sources, fields, templates, form handlers, the runtime, permissions, events, exceptions |
| [Commands](commands.md) | `manage.py` commands |
| [Pages and scripts](frontend.md) | The `mcms/page.html` template, the HTML MCMS renders, globals for plugin scripts |
| [Codes](codes.md) | Event codes and system-check ids |

## Installing: optional extras

`pip install django-mcms` needs only Django. Optional features need more
libraries, installed by naming an *extra*:

| Extra | Installs | Adds | Without it |
| --- | --- | --- | --- |
| `images` | Pillow | Image sizes, smaller copies and `srcset` ([mcms.files](../Packages/files.md#images-sizes-and-smaller-copies)) | Images are shown at their original size; system check `mcms_files.I001` says so |
| `postgres` | psycopg | The Postgres database driver | Use another database, or install a driver yourself |
| `all` | every extra above | Everything optional | |

```bash
pip install "django-mcms[images]"            # one extra
pip install "django-mcms[images,postgres]"   # several
pip install "django-mcms[all]"               # every extra
```

The quotes keep shells from reading the brackets. With uv:
`uv add "django-mcms[images]"`; in a requirements file:
`django-mcms[images]>=0.3`. New extras are added to `all`, and upgrading
never adds an extra you did not choose. MCMS never fails to start because
an extra is missing: the feature falls back, and a system check names the
extra.

## What is public

The public API is what these pages document, plus the formats they refer
to (theme JSON, template JSON, render-tree JSON, `plugin.json`, seed
bundles). Everything else in `mcms` is internal: it is typed and has
docstrings, but it may change in any release. Import public names from
the module shown on these pages.

## Versions

django-mcms follows [semantic versioning](https://semver.org/). Until 1.0:

- a **patch** release (0.1.1) fixes bugs and does not change the public API;
- a **minor** release (0.2.0) may change it, and `CHANGELOG.md` says what
  changed and how to adapt.

From 1.0, the public API changes incompatibly only in a major release.
Stored data (pages, layouts, themes, the render-tree format) is always
upgraded by migrations, never left behind.
