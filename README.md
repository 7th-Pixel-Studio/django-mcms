# django-mcms

A component-based website CMS for Django, by 7th Pixel Studio.

Editors build pages from components in a visual editor. Themes made of
shared design tokens decide how every site looks. Pages show data from your
own Django models through simple `--post.title--` expressions. You keep
full control of your models, migrations and code; MCMS takes care of page
design, theming and data binding.

> **Status: alpha (0.1).** Until 1.0, a minor release may change the
> documented API; [CHANGELOG.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/CHANGELOG.md) says what changed.

## Features

- **Visual editor** for pages, layouts and themes: in-place text editing,
  drag and drop, undo and redo, copy and paste between pages, keyboard
  shortcuts. Changes are saved as drafts and go live on **Publish**.
- **74 components** (text, media, layout, navigation, forms) and 14
  ready-made templates (heroes, pricing, testimonials, contact forms…).
- **Themes** of role tokens and component styles, compiled to CSS, with six
  accessible baseline themes and a theme checker.
- **Your data on pages**: register a model with a field allow-list, then
  list, filter, paginate and look up records from the editor. Path
  parameters (`/blog/<slug>/`), site search and form handling included.
- **Several sites** from one installation, with per-site editors.
- **SEO basics**: titles, descriptions, `noindex`, canonical URLs,
  `sitemap.xml`, `robots.txt`, and automatic redirects when a path changes.
- **Plugins**: declarative packages of templates, scripts and styles, from
  a reviewed plugin store or uploaded by superusers. No plugin code runs on
  the server.
- **Safe by default**: escaped output, URL attributes that cannot run
  script, upload checks, editor permissions per site.

## Requirements

- Python 3.13 or newer
- Django 6.0 or newer
- Any database Django supports; PostgreSQL is recommended for production

## Quick start

```bash
pip install "django-mcms[images]"   # or django-mcms, or django-mcms[all]
```

`[images]` adds Pillow, for smaller copies of images on phones; `[all]`
adds every optional extra, Postgres's driver included.

In `settings.py`:

```python
from mcms.installed_apps import MCMS_APPS

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.sites",
    *MCMS_APPS,
    # your own apps
]

SITE_ID = 1
MCMS_FILES_STORAGE_ROOT = BASE_DIR / "media"
MCMS_FILES_BASE_URL = "/media/"
```

In `urls.py`, with MCMS's public pages **last** (they match every path):

```python
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/editor/", include("mcms.editor.urls")),
    path("admin/files/", include("mcms.files.urls")),
    path("admin/", admin.site.urls),
    # your own URLs
    path("", include("mcms.urls")),
]

handler404 = "mcms.views.not_found"  # the site's 404 page for every missing URL
```

Then:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py mcms_seed load baseline-business --activate-theme
python manage.py runserver
```

Open <http://localhost:8000/> for the site and
<http://localhost:8000/admin/> to edit it (**MCMS Pages › Pages › Edit
with MCMS**). The full walkthrough, including serving uploaded files in
development, is [Getting started](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/docs/Guides/01-Getting-started.md).

## Documentation

The documentation site, <https://7th-pixel-studio.github.io/django-mcms/>,
has every page below with diagrams, search and a version menu (one copy per
release). The same pages are Markdown in `docs/`:

- [Guides](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/docs/Guides/README.md): getting started, editing, themes, your
  data, components, plugins, several sites, deploying, access and members.
- [API reference](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/docs/API/README.md): settings, URLs, extension points,
  commands.
- [Architecture](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/docs/README.md): how MCMS is built and why (ADRs).
- [DEVELOPMENT.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/DEVELOPMENT.md): working on MCMS itself, and a demo site
  that runs with no setup.

## Contributing

Issues and pull requests are welcome at
<https://github.com/7th-Pixel-Studio/django-mcms>. Read
[DEVELOPMENT.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/DEVELOPMENT.md) first: it covers setting up, the checks
every change must pass, and the conventions. Changes to the editor or the admin
are also checked by hand with
[TESTS.md](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/TESTS.md).

Plugins are submitted to the
[plugin store](https://github.com/7th-Pixel-Studio/mcms-plugin-store).

## Licence

BSD 3-Clause. See [LICENSE](https://github.com/7th-Pixel-Studio/django-mcms/blob/main/LICENSE).
