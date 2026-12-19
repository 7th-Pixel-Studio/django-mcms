# mcms.pages

Pages: their paths, versions (draft and published), search-engine fields and
redirects, and finding the page for a URL.

## Pages and versions

A page (`PageModel`) has a site, title, path, layout, and search-engine
fields. Its content is in versions (`PageVersionModel`): the editor works on
the draft; visitors see the published version. `PageRepository` creates,
saves and publishes them; `Page` is the domain object. Publishing keeps a
draft copy of the published content; `has_unpublished_changes(page_id)` tells
whether the draft differs from the published version (the editor shows
**Publish** only then).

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

Redirects are read from the database on every request, so deleting or
changing one takes effect at once on the server. Browsers keep a 301 without
asking again unless told otherwise, so MCMS sends its 301s with
`Cache-Control: max-age=3600`: a browser that followed a deleted redirect
follows it for at most another hour. Search engines still treat it as
permanent.

## Public URLs

Include `mcms.urls` last in the project's URLs. It serves:

- every published page as a complete HTML document (template `mcms/page.html`,
  which a project can override);
- `/sitemap.xml`: published pages of the request's site, except "noindex"
  pages and paths with parameters;
- `/robots.txt`: allows everything and points to the sitemap;
- for a path with no page, or a page whose *required* data is missing, the
  site's 404 page (Site settings) or a default "Page not found" page, with
  status 404. The chosen 404 page is left out of the sitemap.

## Site search

Publishing a page stores the text of its components (text fields only; not
data-bound values) for search. `manage.py mcms_reindex` rebuilds it for every
published page, for example after an upgrade.

A results page: a GET form with a `q` field whose action is the results page,
and on that page a node with a data context of type **Search** and source
`--query.q--`. Each result has `title`, `path`, `description` and `excerpt`;
the usual `limit` and `pagination` apply. Pages marked "noindex", drafts and
paths with parameters are not searched. PostgreSQL uses ranked full-text
search; other databases match every word.

## Forms

A Form component with `method` "post" and `action` `/forms/<handler>/` sends
its fields to a form handler. The built-in handler `store` saves submissions
(admin: Form submissions). Name a form with a hidden `form` field; set where
visitors go afterwards with a hidden `next` field (a path on the site). A
normal post is redirected with `?form=sent` or `?form=error`; JavaScript
requests (`Accept: application/json`) get `{"ok", "message", "errors"}`.

Register your own handler in an `AppConfig.ready()`:

```python
from mcms.pages.forms import FormResult, form_handlers


def subscribe(request, submission):
    if "email" not in submission.data:
        return FormResult(
            ok=False, message="Please give your email.", errors={"email": "Required"}
        )
    newsletter.add(submission.data["email"])
    return FormResult(message="You are subscribed.")


form_handlers.register("subscribe", subscribe)
```

Protection:

- **CSRF token:** added to every POST form when it is drawn.
- **Spam trap:** also added to every POST form: a field `mcms_website`
  placed off-screen, out of the tab order and hidden from screen readers.
  People leave it empty; a submission with it filled in is answered "sent"
  and dropped (no handler, no e-mail).
- **Submission limit:** `MCMS_FORMS_RATE_LIMIT` (default `(5, 600)`: five
  submissions per visitor address and site in ten minutes; `None` turns it
  off). Over it, the answer is status 429 ("Too many submissions…") and
  `form.rate_limited` is logged. The count is kept in Django's cache: with
  several server processes, configure a shared cache (Redis, Memcached or
  the database cache), or each process counts on its own. Behind a proxy,
  set `MCMS_FORMS_CLIENT_IP_HEADER` (such as `"X-Forwarded-For"`) so the
  visitor's address is used, not the proxy's; only behind a proxy that sets
  it, since visitors can send the header themselves.
- **Size:** at most 50 fields of at most 5,000 characters. File uploads are
  not handled.

A handler that raises is logged (`form.handler_failed`) and the visitor gets
a message with the error id.

### E-mail notification

After any handler accepts a submission, MCMS e-mails it (form name, page and
every field) to the site's **form notification e-mails** (Site settings), or,
if the site has none, to `MCMS_FORMS_NOTIFY_EMAILS`. The visitor's `email`
field, when it is a valid address, becomes the Reply-To, so answering the
e-mail answers the visitor. Sending uses Django's e-mail settings
(`EMAIL_BACKEND`, `EMAIL_HOST`…, `DEFAULT_FROM_EMAIL`). A failure to send
never loses the submission or bothers the visitor: it is logged as
`form.notification_failed`. The e-mail is sent while the visitor waits; a
slow mail server makes sending the form slow.

### In the browser: hooking plugins in

The bundled `mcms_form` plugin sends POST forms in the background (GET forms,
such as a search box, load normally; `data-mcms-form="native"` leaves a form
to the browser) and fires these events on the form (they bubble, and
`event.detail.form` is the form):

| Event | When | `preventDefault()` |
| --- | --- | --- |
| `mcms:form:submit` | Before sending | Stops the submission |
| `mcms:form:response` | Every answer (`detail.status`, `detail.data`) | — |
| `mcms:form:success` | Accepted (`detail.data.message`) | Replaces the plugin's thank-you message |
| `mcms:form:error` | Refused or failed (`detail.message`, `detail.data.errors`) | Replaces the plugin's error message |

This is how plugins hook into form submissions: they run in the visitor's
browser, as plugins cannot run code on the server. For example, a plugin's
script that counts sent contact forms in an analytics tool:

```js
document.addEventListener("mcms:form:success", (event) => {
  if (event.detail.form.name === "contact") {
    window.analytics?.track("Contact form sent");
  }
});
```

Code that must run on the server for each submission (a CRM, a newsletter)
is a form handler, registered by your own Django app or an `mcms.contrib`
extension, as above.

## Development

```bash
uv run pytest tests/pages
```
