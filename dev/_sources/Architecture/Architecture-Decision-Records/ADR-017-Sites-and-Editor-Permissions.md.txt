# ADR-017: Sites and Editor Permissions

**Status:** Accepted (16 December 2026)

## Context

7th Pixel Studio runs several websites and wants to serve them from one MCMS
installation. Editing must be limited: not every Django staff user should
change MCMS content, and an editor of one site should not change another.

## Decision

### Sites

1. MCMS uses Django's sites framework (`django.contrib.sites`) for site
   records. It is required; a system check (`mcms.E101`) reports when it is
   missing.
2. **Pages and layouts belong to one site.** Their identifiers (and a page's
   path) are unique within a site, not across sites.
3. **Themes, plugins and media are shared** by all sites.
4. Each site may have MCMS settings (`mcms.sites.models.SiteSettings`): the
   theme it uses and the editors who may change it.
5. The theme for a site is chosen in this order: the site's chosen theme, the
   theme marked active for the installation, then the theme bundled with MCMS.
6. The site of a request is found by `get_current_site`: `SITE_ID` when set
   (one site), otherwise the request's host name (several sites). An unknown
   host is a 404.

### Editors

1. An **editor** is an active staff user who is a superuser or a member of the
   "MCMS Editors" group. The group is created after `migrate`, with admin
   permissions for pages, layouts, themes, files and templates.
2. Superusers may edit every site. Other editors may edit the pages and
   layouts of the sites that list them as editors.
3. Shared items (themes, media) may be changed by any editor.
4. Plugins and site settings are managed by superusers only.
5. Any editor of a site may publish its pages.

## Consequences

### Positive

- One installation serves several sites, each with its own theme and editors.
- Access is explicit: being staff no longer grants editing rights.

### Negative

- Every page and layout query must say which site it is for. Repositories
  default to `SITE_ID`, so single-site projects need no changes; multi-site
  code must pass the site.
- Projects must add `django.contrib.sites` to `INSTALLED_APPS`.

## Alternatives considered

### A custom Site model

Rejected: Django's sites framework already matches sites to domains, is used
by the sitemap framework (milestone M3) and by third-party apps.

### Per-site Django groups

Rejected: one "MCMS Editors" group plus a per-site editor list is simpler to
manage than a group for every site.
