# Several sites

One MCMS installation can serve several websites, each with its own domain,
pages and layouts. 7th Pixel Studio uses this to run client sites from one
deployment.

## What is shared and what is not

| Per site | Shared by all sites |
| --- | --- |
| Pages and their paths | Themes |
| Layouts | Plugins |
| Redirects, form submissions, the sitemap | Files (media library) |
| Which theme the site uses, and its editors | Components and templates |

## Setting it up

1. In settings, **remove** `SITE_ID`. MCMS then finds the site from the
   request's domain.
2. Add every domain to `ALLOWED_HOSTS`.
3. In the admin, **Sites › Sites**: add one site per domain
   (`www.example.com`), with its name (used in page titles).
4. **MCMS Sites › Site settings**: add settings for each site, choosing its
   theme and its editors.

A request for a domain that has no site is a 404.

To load starter content into one site:

```bash
python manage.py mcms_seed load baseline-business --site www.example.com --activate-theme
```

## Editors

An editor (staff, in the **MCMS Editors** group) can edit the pages and
layouts only of the sites that list them in their Site settings. The page
and layout lists in the admin show only those sites, and the editor refuses
the others. Themes and files are shared, so any editor can change them;
keep that in mind when giving people access.

Superusers can edit everything.

## Paths and identifiers

Paths are unique within a site, so `/about/` can exist on every site.
Layout identifiers are also per site: each site can have its own `main`.

## One site again

Set `SITE_ID` back to the site's id. Everything then belongs to that site,
whatever the domain.
