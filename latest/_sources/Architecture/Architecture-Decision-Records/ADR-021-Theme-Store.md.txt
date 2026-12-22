# ADR-021: Theme store

**Status:** Accepted (22 December 2026)

## Context

Sites start from a theme. The six baseline themes ship with MCMS; more
themes should come from somewhere people can trust, be tried before being
installed, and bring sample pages that show what they are for. A theme
installed on a live site may have been changed in the admin since, so an
update must not throw those changes away.

## Decision

1. **A store like the plugin store.** `7th-Pixel-Studio/mcms-theme-store`
   lists reviewed themes in an `index.json` of the plugin store's format
   (`themes` in place of `plugins`); each release pins a repository,
   commit, folder and digest, and may say which MCMS it needs
   (`requires_mcms`, ADR-015). MCMS installs only what was reviewed.
2. **A theme package** is a seed bundle with a store manifest: the theme;
   the layouts, shared sections and pages of its **starter**, which are
   also its **sample** for previews; **templates** offered in the editor on
   sites using the theme; and the **plugins** it needs
   (`mcms.themestore.package`).
3. **Previews need nothing but MCMS and the stores.** Pages may use only
   MCMS's components, bundled plugins and the plugins the manifest lists,
   place only the package's own shared sections, and read no site's data,
   so the store can install each release with its plugins in a released
   MCMS, render it, and publish static previews and screenshots on its
   GitHub Pages. The admin shows them in a sandboxed frame.
8. **Plugins come with the theme, with consent.** A theme lists the
   plugins it needs, with the versions that fit. Installing a theme whose
   plugins are not ready lists them; a superuser's confirmation (or
   `--with-plugins`) installs them from the plugin store, which reviewed
   them, and turns them on. A plugin that cannot be provided stops the
   install. Themes cannot bring plugins of their own.
9. **Reuse at two levels.** Shared sections (ADR-019) in a starter are
   edited once and change every page placing them; templates are copied
   into a page and then belong to it. Layouts are frames any page can
   choose. Starters are made for the theme's kind of site (a blog, a
   portfolio…), not one generic sample.
4. **Pictures are licensed and credited.** Pictures are `data:` images or
   Unsplash images, each with a credit in the manifest that the page shows.
5. **Each version is its own theme.** Installing never replaces a theme:
   a newer version arrives beside the old one (`business-1-1-0`), and sites
   switch when their owner chooses.
6. **Starters add, never overwrite.** A starter loads into any site; taken
   identifiers and paths get new ones, and pages are drafts unless asked.
7. **Superusers only**, like plugins.

(Points 8 and 9 were added on 22 December 2026, before 0.4.0, at M14c.)

## Consequences

- Themes edited in the admin keep their edits through updates; old versions
  stay until someone deletes them.
- A theme's sample shows real pages, not only colours, and the same pages
  start a site.
- Theme authors cannot use their own data in samples; they can use store
  plugins, at the cost of sites installing them too. A theme's plugins must
  be listed in the plugin store first.
- Starters that place shared sections and plugins give sites working,
  editable building blocks instead of static samples.
- `export-package` turns a theme made in the admin into a package, so
  themes can be built in MCMS itself.
