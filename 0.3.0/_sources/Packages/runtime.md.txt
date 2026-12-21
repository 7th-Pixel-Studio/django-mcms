# The runtime (`mcms`)

The top-level package wires the sub-packages together and serves the public
site. It is the app `mcms.apps.MCMSConfig` (label `mcms`), last in
`MCMS_APPS`.

| Module | Contents |
| --- | --- |
| `mcms.runtime` | `MCMSRuntime` and `get_runtime()` |
| `mcms.views` | Public views: pages, sitemap, robots.txt, form submissions |
| `mcms.urls` | The public URLs ([API: URLs](../API/urls.md)) |
| `mcms.installed_apps` | `MCMS_APPS` |
| `mcms.management.commands` | `mcms_seed`, `mcms_theme`, `mcms_reindex`, `mcms_plugins` |

## MCMSRuntime

One object per process holds the shared services: the component and data
registries, the data context executor, the design manager, the page
repository, the plugin manager and the layout manager. `get_runtime()`
builds it on first use (thread-safe) from the apps' registries.

Building the runtime has no side effects: it reads nothing from the
database and writes no files. Everything that can change while the site
runs (pages, layouts, themes, which plugins are on) is read from the
database for each request, so every process sees changes at once.

For a request, `page_response(request)`:

1. finds the request's site, then the page or redirect for the path
   (`find`);
2. joins the page into its layout ([mcms.layouts](layouts.md));
3. renders the tree with the site's theme and the request's data
   ([mcms.render](render.md));
4. puts the result in `mcms/page.html` with the theme CSS and the plugins'
   scripts and styles.

A broken tree is answered with 500 and an error id; with `DEBUG`, the
exception is raised so Django shows it.

## Development

```bash
uv run pytest tests/test_runtime.py
```
