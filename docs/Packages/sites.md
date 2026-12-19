# mcms.sites

Several websites from one MCMS installation. See
[ADR-017](../Architecture/Architecture-Decision-Records/ADR-017-Sites-and-Editor-Permissions.md).

## Responsibilities

- `SiteSettings`: per-site theme, editors and **404 page**
  (`not_found_path`: the path of one of the site's pages without parameters;
  empty for MCMS's default page), and **form notification e-mails** (where
  form submissions are e-mailed; see
  [mcms.pages](pages.md#e-mail-notification)) (admin: superusers only).
- `services`: find the current site (`current_site`), the default site
  (`default_site_id`, from `SITE_ID`), and who may edit a site
  (`can_edit_site`, `editable_site_ids`).
- `admin_base.SiteScopedModelAdmin`: base admin that limits editors to their
  sites' objects; used by the page and layout admins.
- System check `mcms.E101`: `django.contrib.sites` must be installed.

## One site or several

- **One site:** set `SITE_ID = 1`. Everything belongs to that site.
- **Several sites:** remove `SITE_ID`, create a `Site` per domain in the admin,
  and add `SiteSettings` for each to choose its theme and editors.
