# mcms.seeds

Seed bundles: starter content (a theme, layouts, pages) kept as files and
loaded into a site with `manage.py mcms_seed`. MCMS ships the six baseline
themes as bundles; projects add their own.

Loading never happens by itself: starting a site never writes to the
database.

## A bundle

```text
blog/
├── manifest.json
├── theme.json
├── layouts/main.json
└── pages/home.json
```

```json
{
  "identifier": "blog",
  "name": "Blog starter",
  "description": "An editorial blog with a home page.",
  "theme": "theme.json",
  "layouts": [
    {"identifier": "main", "name": "Main", "file": "layouts/main.json"}
  ],
  "pages": [
    {
      "identifier": "home", "title": "Home", "slug": "home", "path": "/",
      "layout": "main", "file": "pages/home.json", "publish": true
    }
  ]
}
```

- `theme`, `layouts` and `pages` are optional.
- `file` paths are relative to the bundle folder and may not leave it.
- A page's `layout` is one of the bundle's layouts, or one that already
  exists on the target site.
- Layout and page files hold a render tree in its stored form
  (`{"version": 1, "tree": {…}}`).

## Where bundles are found

The built-in folder (`mcms/seeds/bundles/`) first, then each folder in
`MCMS_SEED_DIRS`. Identifiers must be unique across all folders.

## Loading

```bash
python manage.py mcms_seed list
python manage.py mcms_seed load blog --site www.example.com --activate-theme
```

- Everything is loaded in one transaction: if any part fails, nothing is
  saved.
- What exists is skipped, never overwritten: a theme with the same
  identifier, a layout or page with the same identifier on the site.
  Loading twice is safe.
- A page whose path is already used by another page on the site is an
  error (and so nothing is saved).
- The theme is checked like every theme ([mcms.design](design.md)).
- `--activate-theme` sets the site's theme in its Site settings.

## Development

```bash
uv run pytest tests/seeds
```
