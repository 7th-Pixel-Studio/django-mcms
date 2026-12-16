# django-mcms

A component-based website CMS for Django, by 7th Pixel Studio.

Pages are built from a tree of components in a visual editor, styled by themes made
of shared design tokens, and filled with data from your Django models through simple
`--post.title--` expressions. Developers keep full control of models, migrations
and custom code; MCMS takes care of page design, theming and data binding.

> **Status: alpha.** The project is being overhauled before its first release.
> Progress is tracked in [DEVELOPMENT.md](DEVELOPMENT.md).

## Requirements

- Python 3.13 or newer
- Django 6.0 or newer
- Any database Django supports; Postgres is recommended for production

## Installation

```bash
pip install django-mcms            # or: pip install "django-mcms[postgres]"
```

Then add the MCMS apps to `INSTALLED_APPS`:

```python
from mcms.installed_apps import MCMS_APPS

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",  # required: pages and layouts belong to a site
    *MCMS_APPS,
    # your own apps
]

SITE_ID = 1  # one site; leave unset to serve several sites by domain
```

Add the URLs, with MCMS's public pages **last** (they match every path):

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/editor/", include("mcms.editor.urls")),
    path("admin/files/", include("mcms.files.urls")),
    path("admin/", admin.site.urls),
    # your own URLs
    path("", include("mcms.urls")),  # pages, /sitemap.xml, /robots.txt
]
```

Run `python manage.py migrate`. To let someone edit content, make them staff,
add them to the "MCMS Editors" group (created by `migrate`), and list them as
an editor in the site's Site settings in the admin.

Starter content can be loaded from seed bundles:
`python manage.py mcms_seed list` and `python manage.py mcms_seed load <name>`.

## Trying it out

The repository includes a demo site that runs on SQLite with no setup. See
[DEVELOPMENT.md](DEVELOPMENT.md#quick-start).

## Documentation

- [DEVELOPMENT.md](DEVELOPMENT.md): setting up, conventions, progress
- [docs/](docs/README.md): architecture, design decisions (ADRs) and sub-package pages

## Licence

BSD 3-Clause. See [LICENSE](LICENSE).
