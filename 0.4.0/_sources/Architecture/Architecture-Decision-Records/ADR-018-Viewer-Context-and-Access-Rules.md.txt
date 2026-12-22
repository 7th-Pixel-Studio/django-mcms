# ADR-018: Viewer Context and Access Rules

**Status:** Accepted (21 December 2026)

## Context

Sites need content for some visitors only: members' pages, a story whose
end is for subscribers, a staff notice, a teaser for guests. A project that
sells memberships also needs rules that depend on its own data (a tier, a
level). MCMS must not know about payments or sign-up, must stay optional
(no rules: nothing changes), and must never send restricted content to a
browser that may not see it.

## Decision

1. **The viewer** (`mcms.core.access.Viewer`) is built once per request
   (`viewer_for`) from what Django knows: signed in, staff, groups, a name.
   The setting `MCMS_VIEWER_CONTEXT` names a project function
   `f(request) -> dict` whose keys add fields (text, numbers, yes/no, lists
   of text). Built-in fields cannot be replaced. If the function fails, the
   viewer has only the built-in fields and the error is logged.
2. **Access rules** (`AccessRule`) say who may see something: everyone,
   guests, signed-in visitors, staff, members of any of some groups, or a
   condition on one viewer field (`is`, `is not`, `is one of`, `is at
   least`, `is at most`). A missing field never passes.
3. **Where rules apply**
   - *Pages*: `PageModel.access` (`PageAccess`): the rule and what others
     get: sign in (guests go to `LOGIN_URL`; signed-in visitors get a 403
     "No access" page), another page of the site (with `?next=`), or a 404.
   - *Elements*: the global fields `access`, `access_groups`,
     `access_field`, `access_operator`, `access_value`. An element (with
     everything inside it) is not rendered for a viewer the rule refuses.
   - *Data sources*: `access` (a rule: refused viewers see no records; a
     required lookup is a 404), `for_viewer(queryset, viewer)` (records
     per viewer), and `field_access` (rules per field: a refused viewer
     reads the field as empty and may not filter or order by it; such
     fields cannot be lookup or default ordering fields).
4. **Server side only.** Rules are checked while rendering; nothing is
   hidden with CSS for visitors. A rule that cannot be read hides the
   element (or lets only staff see the page): mistakes never show more.
5. **The renderer stays user-agnostic**: it receives the viewer
   (`Renderer.render(viewer=…)`), never reads the request's user. Without a
   viewer it renders for a guest. The editor passes `EVERYTHING`, which
   every rule allows, and marks elements with rules (`data-mcms-access`) so
   **Preview as** can hide them in the browser.
6. **Expressions** read the viewer's fields as `--viewer.<field>--`.
7. **Caching and search.** A response that depends on the viewer (a page
   rule, an element rule, a viewer field, a data source that depends on the
   viewer) is sent with `Cache-Control: private` and `Vary: Cookie`. Pages
   with a rule are left out of the sitemap and search; the text of
   elements with a rule is never stored for search.

## Consequences

- No rules, no change: existing sites behave as before.
- Membership, billing and sign-up remain the project's (or a separate
  package's): they only fill in the viewer.
- Full-page caching (M15) must treat private responses per viewer, or keep
  the static parts only.
- Conditions on project fields cannot be previewed in the editor; **Preview
  as** shows them only under "Everyone (editing)".
