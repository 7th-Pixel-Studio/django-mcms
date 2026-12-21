# Access and members

Some content is for some visitors only: a members' area, the second half of
a story, a notice for staff, a "Sign in to read on" box for guests. MCMS
checks who may see what **on the server**, for every request: content a
visitor may not see is never sent to their browser.

Nothing changes until you add a rule. MCMS does not handle sign-up or
payments; it uses what Django knows about the visitor, plus anything your
project adds (a membership tier, say).

## Who is looking: the viewer

For every request MCMS builds the **viewer**:

| Field | Value |
| --- | --- |
| `signed_in` | Whether they are signed in |
| `staff` | Whether they are staff |
| `groups` | Their Django groups (**Users › Groups** in the admin) |
| `name` | Their first name, or username; empty for guests |
| your fields | Whatever your project adds (below) |

Pages can show these: `Hello, --viewer.name--`.

## Rules

A rule says who may see something:

| Who | Sees it |
| --- | --- |
| Everyone | Everyone (no rule; the default) |
| Guests only | Visitors who are not signed in ("Sign in to read on") |
| Signed-in visitors | Anyone signed in |
| Staff | Staff users |
| Members of groups | Members of any of the groups named (`Members, Volunteers`) |
| Visitors matching a condition | Visitors whose viewer field matches: `tier` is `gold`, `tier` is one of `silver, gold`, `level` is at least `2` |

A condition on a field the viewer does not have never matches. A rule that
is not complete (no group named, "at least" without a number) hides what it
is on, and the editor's status bar says why.

## A members-only page

In the admin, open the page (**MCMS Pages › Pages**) and set **Who can see
this page**, then what happens to **visitors who may not see it**:

| Choice | Guests | Signed in, but not allowed |
| --- | --- | --- |
| Ask guests to sign in | Sent to `LOGIN_URL`, then back to the page | A "No access" page (status 403) in the site's theme |
| Send them to another page | Sent to that page (`/join/`), with `?next=` the page they wanted | The same |
| Answer "page not found" | A 404: the page's existence is not given away | The same |

Pages with a rule are left out of the sitemap and of site search.

For sign-in to work, your project needs a login page: set Django's
`LOGIN_URL` to it. For example, with Django's own views:

```python
# urls.py, before MCMS's pages
urlpatterns = [
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("mcms.urls")),
]

# settings.py (Django's default)
LOGIN_URL = "/accounts/login/"
```

(django-allauth gives sign-up, password reset and e-mail confirmation as
well.)

## Members-only parts of a page (and previews)

In the page editor, select an element and open **Access** in its
properties. Its rule covers the element and everything inside it. Elements
with a rule are outlined on the canvas.

For a preview, leave the page open to everyone and put the rest of it in a
section that only members see; add a box for guests ("Guests only") that
invites them to sign in or join. Search engines and guests then see the
preview, members see everything, and members-only text is never stored for
site search.

**Preview as**, above the canvas, shows the page as a guest, a signed-in
visitor, staff, or a member of one of your groups would see it. Elements
that depend on a condition (your project's fields) show only under
**Everyone (editing)**.

## Adding your own fields: `MCMS_VIEWER_CONTEXT`

Point the setting at a function that takes the request and returns a dict;
its keys become viewer fields:

```python
# members/viewer.py
def viewer_fields(request):
    member = getattr(request.user, "membership", None)
    if member is None or not member.is_active:
        return {"tier": "free", "level": 0}
    return {"tier": member.tier, "level": member.level}


# settings.py
MCMS_VIEWER_CONTEXT = "members.viewer.viewer_fields"
```

- Keys: lowercase letters, digits and `_` (`tier`, `renews_on`); the
  built-in fields cannot be replaced.
- Values: text, numbers, yes/no, or lists of text.
- It runs once per request (keep it fast: one query, or a cached value).
- If it fails, the error is logged and the viewer has only the built-in
  fields, so conditions on your fields refuse: a failure never shows more.

Rules can then use the fields (**Visitors matching a condition**: `tier`
is one of `silver, gold`), and pages can show them (`--viewer.tier--`).

### Connecting billing

Your billing code (Stripe, Paddle, PayPal, a local provider…) keeps your
membership model up to date, usually from the provider's webhooks; the
viewer function reads that model. MCMS never talks to the provider.

## Data for some visitors only

A data source can have a rule, and can narrow its records per viewer:

```python
from mcms.core.access import AccessRule, Audience

registry.register(
    "member_posts",
    Post,
    fields=["title", "slug", "body"],
    lookup_fields=["slug"],
    access=AccessRule(Audience.SIGNED_IN),
    for_viewer=lambda posts, viewer: posts.filter(
        level__lte=viewer.extra.get("level", 0)
    ),
)
```

A viewer the rule refuses sees no records (a required lookup answers 404).
`for_viewer` gets the source's records and the viewer, and returns the ones
that viewer may see.

### Single fields for some visitors only

A source can also restrict single fields, with `field_access`:

```python
from mcms.core.access import AccessRule, Audience, Operator

registry.register(
    "posts",
    Post,
    fields=["title", "summary", "body", "download_url", "author.name"],
    field_access={
        "body": AccessRule(Audience.SIGNED_IN),
        "download_url": AccessRule(
            Audience.CONDITION, field="tier", operator=Operator.IN, value="gold"
        ),
        "author": AccessRule(Audience.STAFF),  # covers author.name too
    },
)
```

- A visitor a field's rule refuses reads it as empty: `--post.body--`
  shows nothing, and the value never leaves the server.
- Pages cannot filter or order by such a field for that visitor (the query
  fails, as a query on an unknown field would), so its value cannot be
  guessed from the results.
- A restricted field cannot be a lookup field or in the source's default
  ordering (registering it so is refused).
- In the editor every field is offered; the data mapping marks restricted
  ones (`"restricted": true`).

Use it with an element rule to show something else to others: put
`--post.body--` in a section for signed-in visitors, and a "Sign in to read
the rest" box for guests.

## Caching

A page that depends on who is looking (a page rule, an element rule,
`--viewer.…--`, a data source with a rule or `for_viewer`) is sent with
`Cache-Control: private` and `Vary: Cookie`, so shared caches and CDNs do
not give one visitor's page to another. Other pages are unchanged.

The full design is in
[ADR-018](../Architecture/Architecture-Decision-Records/ADR-018-Viewer-Context-and-Access-Rules.md).
