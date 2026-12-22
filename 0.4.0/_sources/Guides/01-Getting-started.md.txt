# Getting started

This guide adds MCMS to a new Django project and publishes a first page. It
takes about ten minutes.

You need Python 3.13 or newer. MCMS works with any database Django supports;
this guide uses SQLite, and [Deploying](08-Deploying.md) covers Postgres.

## 1. Create a project

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install "django-mcms[images]"   # images: smaller copies for phones
django-admin startproject mysite .
```

`[images]` also installs Pillow, so pages can send phones smaller copies of
each image. `pip install django-mcms` works too; images are then shown at
their original size. The optional extras are listed in the
[API reference](../API/README.md#installing-optional-extras).

## 2. Settings

In `mysite/settings.py`:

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
    # your own apps come after MCMS
]

SITE_ID = 1

# Uploaded files (images, documents). Outside your code, served at the URL.
MCMS_FILES_STORAGE_ROOT = BASE_DIR / "media"
MCMS_FILES_BASE_URL = "/media/"
```

`MCMS_APPS` lists the MCMS apps in the order they must be installed. Your own
apps go after them, because they usually register things with MCMS when they
start (see [Showing your data](04-Showing-your-data.md)).

## 3. URLs

In `mysite/urls.py`:

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/editor/", include("mcms.editor.urls")),
    path("admin/files/", include("mcms.files.urls")),
    path("admin/", admin.site.urls),
    # your own URLs go here
]

# Uploaded files in development only (DEBUG); in production your web server
# serves them (see Deploying).
urlpatterns += static(
    settings.MCMS_FILES_BASE_URL, document_root=settings.MCMS_FILES_STORAGE_ROOT
)

# Last: every other path is an MCMS page, plus /sitemap.xml and /robots.txt.
urlpatterns += [path("", include("mcms.urls"))]

# Missing URLs (also of your own views) show the site's 404 page.
handler404 = "mcms.views.not_found"
```

`mcms.urls` matches every path, so it must come **last**: anything after it
is never reached.

## 4. Database and first user

```bash
python manage.py migrate
python manage.py createsuperuser
```

`migrate` also creates the **MCMS Editors** group (see
[Editing pages](02-Editing-pages.md#who-can-edit)).

## 5. Starter content

MCMS ships six baseline themes as *seed bundles*: a theme, a layout called
`main` and a home page at `/` showing the components in that theme.

```bash
python manage.py mcms_seed list
python manage.py mcms_seed load baseline-business --activate-theme
```

`--activate-theme` makes the bundle's theme the site's theme. Loading a
bundle again is safe: it skips what already exists.

## 6. See it

```bash
python manage.py runserver
```

- <http://localhost:8000/> is the home page, as visitors see it.
- <http://localhost:8000/admin/> is the admin. Under **MCMS Pages › Pages**,
  **Edit with MCMS** opens the page in the editor.

Change a heading on the canvas (double-click it), then **Publish**. Reload
the home page to see the change.

## 7. A page of your own

In the admin, **MCMS Pages › Pages › Add page**: give it a title, an
identifier and slug (`about`), and the path `/about/`, and save. Open it with **Edit with MCMS**, choose the
`main` layout under **Select Layout**, and add content from the
**Components** tab (templates are at the end of it). Publish, and it is live at
`/about/`.

## Next

- [Editing pages](02-Editing-pages.md): the editor in detail.
- [Themes](03-Themes.md): make the site look like yours.
- [Showing your data](04-Showing-your-data.md): pages that list your models.
- The repository's demo project (`mcms-demo/`) is a complete example; see
  `DEVELOPMENT.md` to run it.
