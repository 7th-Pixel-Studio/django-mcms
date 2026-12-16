# mcms.pages

Pages: their paths, versions (draft and published), search-engine fields and
redirects, and finding the page for a URL.

## Pages and versions

A page (`PageModel`) has a site, title, path, layout, and search-engine
fields. Its content is in versions (`PageVersionModel`): the editor works on
the draft; visitors see the published version. `PageRepository` creates,
saves and publishes them; `Page` is the domain object.

| Field | Used for |
| --- | --- |
| `title` | `<title>`, formatted by `MCMS_PAGE_TITLE` (default `"{title} | {site}"`) |
| `description` | `<meta name="description">` |
| `language` | `<html lang>`; empty means `LANGUAGE_CODE` |
| `noindex` | `<meta name="robots" content="noindex">`, and left out of the sitemap |

## Paths with parameters

A path may contain parameters: `/blog/<slug>/`, `/shop/<int:id>/`. Converters
are `str` (default; anything but `/`), `slug` and `int`. The page reads them as
`--url.slug--`, usually in a data context lookup:

```json
{"lookup": {"field": "slug", "value": "--url.slug--"}, "required": true}
```

With `"required": true`, a slug with no record is a 404.

For a request path, MCMS uses, in order: the published page with exactly that
path; a redirect from that path; published pages with parameters, the most
specific (most fixed text) first. A path without its trailing slash is
redirected to the path with it when that has a page. Nothing found is a 404.

## Redirects

When a page's path changes, the old path is redirected (301) to the new one.
Redirects to the old path are updated, so there are no chains, and a redirect
from the new path is removed. Redirects can be added and edited in the admin
(301 permanent or 302 temporary); the target may be a full URL.

## Public URLs

Include `mcms.urls` last in the project's URLs. It serves:

- every published page as a complete HTML document (template `mcms/page.html`,
  which a project can override);
- `/sitemap.xml`: published pages of the request's site, except "noindex"
  pages and paths with parameters;
- `/robots.txt`: allows everything and points to the sitemap.

## Development

```bash
uv run pytest tests/pages
```
