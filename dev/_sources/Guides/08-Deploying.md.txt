# Deploying

MCMS is a set of Django apps, so it deploys like any Django project: behind
a web server (nginx, Caddy, Apache) with an application server (gunicorn,
uvicorn, mod_wsgi). This guide lists what MCMS adds. Start from Django's
[deployment checklist](https://docs.djangoproject.com/en/stable/howto/deployment/checklist/).

## Settings

```python
import os

DEBUG = False
SECRET_KEY = os.environ["DJANGO_SECRET_KEY"]
ALLOWED_HOSTS = ["www.example.com"]

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ["POSTGRES_DB"],
        "USER": os.environ["POSTGRES_USER"],
        "PASSWORD": os.environ["POSTGRES_PASSWORD"],
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
    }
}

STATIC_ROOT = "/var/www/example/static"  # collectstatic writes here
MCMS_FILES_STORAGE_ROOT = "/var/lib/example/media"
MCMS_FILES_BASE_URL = "/media/"
MCMS_PLUGINS_ROOT = "/var/lib/example/plugins"
```

- **Database.** Any database Django supports works; PostgreSQL is
  recommended (`pip install "django-mcms[postgres]"`), and site search ranks
  results only on PostgreSQL.
- **Secrets** come from the environment, never from the repository.
- **E-mail.** Form notifications use Django's e-mail settings: set
  `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` (from
  the environment), `EMAIL_USE_TLS` and `DEFAULT_FROM_EMAIL`, and each site's
  **form notification e-mails** in Site settings.
- **Shared cache.** The form submission limit counts in Django's cache. With
  more than one server process (Gunicorn workers…), configure a shared
  cache (Redis, Memcached or `django.core.cache.backends.db.DatabaseCache`).
  Behind a proxy, also set `MCMS_FORMS_CLIENT_IP_HEADER = "X-Forwarded-For"`.
- **Upload size.** A proxy in front of Django has its own limit on request
  size (nginx's default `client_max_body_size` is 1 MB). Set it a little
  above `MCMS_FILES_MAX_UPLOAD_SIZE` (20 MB by default), or the proxy refuses
  larger uploads itself (status 413) before MCMS can say why.
- **404 page.** With `DEBUG = False`, add `handler404 = "mcms.views.not_found"`
  to your root URLconf so that every missing URL shows the site's 404 page
  (choose it in **Site settings**), not Django's plain one.
- **Folders.** `MCMS_FILES_STORAGE_ROOT` and `MCMS_PLUGINS_ROOT` must be
  outside your code, writable by the application, and the same for every
  application server (a shared disk if you run several machines).

Then:

```bash
python manage.py check --deploy
python manage.py migrate
python manage.py collectstatic
```

`check` also reports MCMS problems, such as a plugins folder inside the
code.

## Serving files

| URL | Served by | Notes |
| --- | --- | --- |
| `STATIC_URL` | The web server, from `STATIC_ROOT` | The editor's scripts and styles |
| `MCMS_FILES_BASE_URL` | The web server, from `MCMS_FILES_STORAGE_ROOT` | Uploaded files |
| `/_mcms/plugins/…` | Django | Plugin scripts and styles; cacheable for a year |
| everything else | Django | Pages, `/sitemap.xml`, `/robots.txt`, forms |

For uploaded files, configure the web server to serve them as plain files
only (no scripts or server-side includes) and send
`X-Content-Type-Options: nosniff`. For example, with nginx:

```nginx
location /media/ {
    alias /var/lib/example/media/;
    add_header X-Content-Type-Options nosniff;
}
```

MCMS refuses HTML, script and SVG uploads by default; keep
`MCMS_FILES_ALLOW_SVG` off unless every uploader is trusted.

### Images

Install django-mcms with Pillow (`pip install "django-mcms[images]"`) so
pages offer phones smaller copies of each image. Things to know:

- **Updates.** Pillow reads files that people upload; keep it up to date,
  as you do Django.
- **Upload time.** The copies are made when an image is uploaded, which
  takes a moment for large photos. Images larger than
  `MCMS_IMAGE_MAX_PIXELS` (50 million pixels) are stored but not read.
- **Space.** The copies are WebP files under `renditions/` in
  `MCMS_FILES_STORAGE_ROOT`, usually less than the originals together.
  They are deleted with their image; serve and back them up with the other
  files.
- **Images uploaded before** Pillow was installed, or after
  `MCMS_IMAGE_WIDTHS` changes: run `python manage.py mcms_images rebuild`.

## Content-Security-Policy

If you send a `Content-Security-Policy` header, allow inline styles: the
theme's CSS is an inline `<style>` element and elements styled in the
editor have a `style` attribute (`style-src 'self' 'unsafe-inline'`).
MCMS pages need no inline scripts; plugin scripts are files under
`/_mcms/plugins/`.

## Logging

Problems while rendering pages or handling editor requests are logged to
the `mcms.events` logger, each with an *error id* that the editor shows.
Send it wherever your logs go:

```python
LOGGING = {
    "version": 1,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {"mcms.events": {"handlers": ["console"], "level": "WARNING"}},
}
```

## Caching

The plugin store's index is kept in Django's cache for an hour. With
several application servers, configure a shared cache (Redis, Memcached,
the database) so they agree. Pages themselves are rendered on each request.

Permanent (301) redirects are sent with `Cache-Control: max-age=3600`, so
browsers check again after an hour. If a proxy or CDN in front of the site
caches redirects, keep its lifetime as short.

## Backups

Back up three things together:

1. the database;
2. `MCMS_FILES_STORAGE_ROOT` (uploaded files);
3. `MCMS_PLUGINS_ROOT` (installed plugins; they can also be installed again
   from the store).

## Upgrading

1. Read `CHANGELOG.md` for the versions between yours and the new one.
2. `pip install --upgrade django-mcms`
3. `python manage.py migrate`
4. `python manage.py collectstatic`
5. `python manage.py mcms_reindex` (rebuilds the search text)
6. Restart the application servers.

**To 0.3 on Postgres.** Before 0.3, Postgres stored themes with their
styles in another order than their file (it sorts the keys of JSON), which
could change which of two styles wins on an element. From 0.3 the order is
kept, but a theme stored before keeps the order Postgres gave it until it
is saved from its file again: re-import each theme from the file it was made from (not an export made on Postgres before 0.3)
(`mcms_theme import FILE --replace`) or load its seed bundle again. SQLite
and other databases are not affected.

Until version 1.0, a minor version (0.2 after 0.1) may change documented
behaviour; the changelog says what and how to adapt.
