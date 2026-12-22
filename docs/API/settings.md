# Settings

## Django settings MCMS needs

| Setting | Required value |
| --- | --- |
| `INSTALLED_APPS` | `django.contrib.admin`, `auth`, `contenttypes`, `sessions`, `messages`, `staticfiles`, `sites`, then `*MCMS_APPS` (from `mcms.installed_apps`), then your apps |
| `SITE_ID` | The site's id for one site; **unset** to serve several sites by domain |
| `MIDDLEWARE`, `TEMPLATES` | As `django-admin startproject` creates them: MCMS needs sessions, CSRF, authentication and messages, and templates from app folders (`APP_DIRS: True`) |

`manage.py check` reports `mcms.E101` when `django.contrib.sites` is not
installed.

## MCMS settings

All are optional unless marked.

### Pages

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_PAGE_TITLE` | `"{title} | {site}"` | The `<title>` of pages: `{title}` is the page title, `{site}` the site name. Without a site name, only the page title is used. Must be a string (`mcms.E001`). |

### Access

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_VIEWER_CONTEXT` | `""` | Dotted path of a function `f(request) -> dict` that adds fields to the viewer (`{"tier": "gold"}`), for access conditions and `--viewer.<field>--`. Keys: lowercase letters, digits, `_`; values: text, numbers, yes/no, lists of text. See [Access and members](../Guides/09-Access-and-members.md) |

Django's `LOGIN_URL` is where guests are sent when a page asks them to sign
in.

### Files

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_FILES_STORAGE_ROOT` | **required** | Folder for uploaded files. Outside your code, writable by the application |
| `MCMS_FILES_BASE_URL` | **required** | URL the folder is served at, such as `"/media/"` |
| `MCMS_FILES_MAX_UPLOAD_SIZE` | `20 * 1024 * 1024` | Largest upload, in bytes |
| `MCMS_FILES_ALLOWED_EXTENSIONS` | images, documents, video, audio, fonts, `.zip` | Replaces the accepted extensions, each with its dot (`{".jpg", ".pdf"}`) |
| `MCMS_FILES_ALLOW_SVG` | `False` | Also accept `.svg`. An SVG can contain script: allow it only if every uploader is trusted |

### Images

Used only with Pillow installed (`pip install "django-mcms[images]"`); see
[mcms.files](../Packages/files.md#images-sizes-and-smaller-copies).

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_IMAGE_WIDTHS` | `(480, 800, 1200, 1600, 2400)` | Widths of the smaller copies made of each image, in pixels. After a change, run `mcms_images rebuild` |
| `MCMS_IMAGE_QUALITY` | `80` | WebP quality of the copies, 1 to 100 |
| `MCMS_IMAGE_MAX_PIXELS` | `50_000_000` | Larger images (width × height) are stored and shown as they are, without a size or copies |

The full default list is in [mcms.files](../Packages/files.md#upload-checks).
The files app raises `ImproperlyConfigured` when a file operation needs a
required setting that is missing.

### Forms

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_FORMS_RATE_LIMIT` | `(5, 600)` | At most this many submissions per visitor address and site in this many seconds; `None` turns the limit off. Counted in Django's cache (share it between processes) |
| `MCMS_FORMS_CLIENT_IP_HEADER` | `""` | Header holding the visitor's address behind a trusted proxy, such as `"X-Forwarded-For"` (its first address). Empty: `REMOTE_ADDR` |
| `MCMS_FORMS_NOTIFY_EMAILS` | `[]` | Where to e-mail accepted submissions when a site has no addresses of its own (Site settings) |

### Plugins

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_PLUGINS_ROOT` | unset | Folder for installed plugins: outside your code, writable, shared by every process. Unset, only bundled plugins work (`mcms_plugins.I001`) |
| `MCMS_PLUGINS_MAX_UPLOAD_SIZE` | `20 * 1024 * 1024` | Largest plugin ZIP accepted in the admin, in bytes |
| `MCMS_PLUGIN_STORE_URL` | the store's `index.json` on GitHub | Where the store index is read (HTTPS only); `None` turns the store off |
| `MCMS_PLUGIN_STORE_TIMEOUT` | `10` | Seconds to wait for the store; downloads wait six times as long |
| `MCMS_PLUGIN_STORE_CACHE` | `3600` | Seconds the store index is kept in Django's cache |

### Theme store

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_THEME_STORE_URL` | the store's `index.json` on GitHub | Where the theme store index is read (HTTPS only); `None` turns the store off |
| `MCMS_THEME_STORE_PREVIEWS_URL` | the store's GitHub Pages `/previews` | Where previews and screenshots are (`<theme>/<version>/`); `None` hides them |
| `MCMS_THEME_STORE_TIMEOUT` | `10` | Seconds to wait for the store; downloads wait six times as long |
| `MCMS_THEME_STORE_CACHE` | `3600` | Seconds the store index is kept in Django's cache |

### Seed bundles

| Setting | Default | Meaning |
| --- | --- | --- |
| `MCMS_SEED_DIRS` | `()` | More folders to look for seed bundles in, after the built-in ones |

## Unknown settings

Code that reads an MCMS setting through `mcms.core.settings.mcms_settings`
gets an `AttributeError` for a name MCMS does not define, so a typo fails
loudly instead of using a default.
