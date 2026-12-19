# Showing your data

Pages can show records from your Django models: a list of blog posts, a
page per post, search results. Data reaches a page in two steps: you
**register** what pages may read, and an editor adds a **data context** to
an element of the page.

This guide builds a blog: a list at `/blog/` and a page per post at
`/blog/<slug>/`.

## 1. The model

An ordinary Django model in an app of your own:

```python
# blog/models.py
from django.db import models


class Post(models.Model):
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    summary = models.TextField(blank=True)
    body = models.TextField()
    published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
```

## 2. Register it

Pages can read only what you register, and only the fields you list:

```python
# blog/apps.py
from django.apps import AppConfig, apps


class BlogConfig(AppConfig):
    name = "blog"

    def ready(self) -> None:
        from blog.models import Post

        apps.get_app_config("mcms_data").data_registry.register(
            "posts",
            Post,
            fields=["title", "slug", "summary", "body", "published_at"],
            lookup_fields=["slug"],
            queryset=lambda: Post.objects.filter(published=True),
            ordering=["-published_at"],
        )
```

- `fields` is an allow-list. Nothing else is reachable from a page: not
  other columns, not methods. `author.name` reaches a field of a related
  model.
- `queryset` limits which records pages see (here: published posts only).
- `lookup_fields` are the fields a page may use to find one record.

Put `blog` after `*MCMS_APPS` in `INSTALLED_APPS`.

## 3. The list page

Create a page with the path `/blog/` and open it in the editor.

1. Add a **Section** and, inside it, an **Article** with a **Heading** and a
   **Paragraph**.
2. Select the article. Under **Data Context**, set **Type** `Internal` and
   choose the **Source** `posts` from the list; **Context** is filled in with
   the source's name: change it to `post`. Under **Query**, click
   **+ Limit** and enter `10`.
3. The article is now drawn once per post. In the heading's text, use
   **Insert data…** to put `--post.title--`; in the paragraph,
   `--post.summary--`.
4. Add a **Link** with `href` `/blog/--post.slug--/`.

An expression is written `--name.field--`, and text can mix words and
expressions: `Posted --post.published_at--`. Everything is HTML-escaped.

## 4. A page per post

Create a page with the path `/blog/<slug>/`. The part in angle brackets is a
parameter: `/blog/hello-world/` shows this page with `--url.slug--` =
`hello-world`.

Give its main element a data context: **Type** `Internal`, **Source**
`posts`, **Context** `post`, and this query:

```json
{"lookup": {"field": "slug", "value": "--url.slug--"}, "required": true}
```

In the **Query** editor, click **+ Lookup**, choose the field `slug` (only
the source's `lookup_fields` are offered) and pick `--url.slug--` from
**Insert data…** next to the value (group *URL*). Then click **+ Required**.

With `required`, a slug that matches no post, or a lookup that fails, is a
404 (see [the 404 page](#the-404-page)). Inside, use `--post.title--`,
`--post.body--` and so on. The editor has no URL to look the post up with,
so its canvas shows the first post instead.

Pages with parameters are not listed in the sitemap.

## Filtering, order and pages of results

A query can also filter and order:

```json
{
  "filter": [{"field": "published_at", "op": "gte", "value": "2026-01-01"}],
  "order": ["-published_at"],
  "limit": 6
}
```

In the **Query** editor, **+ Filter** and **+ Order** add a row each (and
**+ Add condition** / **+ Add field** add more): a field from the source, then an
operator and a value, or a direction. Anything else a resolver of yours
understands goes under **Other properties**, typed as an object.

For pages of results, load the data once on an outer element and repeat an
inner one:

1. On the outer element (a **Container**): type `Internal`, source `posts`,
   context `posts`, then click **+ Pagination**. **Key** (default: the
   context's name, `posts`) and **Per page** appear. The context now holds
   `items` and `pagination`.
2. On the article inside it: type `Context`, and choose the source
   `posts › items (this page)` (`--posts.items--`); context `post`. The
   article is drawn once per post of the current page, and **Insert data…**
   offers the posts' fields.
3. Add the **Page Navigation** template inside the outer element. On each
   button, choose `posts` in the menu next to `data-key`, and pick
   `--posts.pagination.pages--` from **Insert data…** for `data-total` (a
   number field takes a number or a data expression).

The page number comes from the URL: `/blog/?posts_page=2`. All operators
and options are in [mcms.data](../Packages/data.md#queries).

## The 404 page

A missing page, or a required data context that finds nothing, answers with
status 404 and a page in the site's theme. By default it is a short "Page not
found" page with a link home. To use your own, create and publish a page (for
example `/not-found/`), then choose it as the **404 page** in the admin's
**Site settings**. It is shown at the address the visitor asked for, not
redirected to, and it is left out of the sitemap. For URLs MCMS does not
serve, add `handler404 = "mcms.views.not_found"` to your root URLconf.

## Data from a JSON file

For small, rarely changing lists (a team, opening hours), a data context of
type `Json` reads a JSON file among your static files, such as
`site/data/team.json`. No model or registration is needed.

## Site search

A data context of type **Search** is like a list from a data source, but
what it lists is your own site's published pages that contain some words.
Its **Source** is those words, usually `--query.q--`: the `q` in the page's
address (`/search/?q=lions`). Like any list, the element is repeated once
per page found, and inside it `--result.title--`, `--result.path--`,
`--result.description--` and `--result.excerpt--` (the text around the
first match) describe that page. Nothing is found when there are no words,
so the element simply does not appear.

Publishing a page stores its text for search. The quickest search:

1. Add the **Search Box** template where visitors should search, for
   example in the layout's header. It is a form (method GET) with a field
   named `q` that opens `/search/?q=…`.
2. Create a page at `/search/` and add the **Search Results** template: an
   article with a Search data context (source `--query.q--`, context
   `result`) holding a linked title and the excerpt. Publish it.

The bundled form plugin leaves GET forms to the browser, so submitting the
box loads the results page; it only sends POST forms in the background.

On PostgreSQL results are ranked by full-text search; on other databases
every word must match. After an upgrade, `python manage.py mcms_reindex`
rebuilds the search text.

## Forms

The **Contact Form** template is a working form: name, e-mail address and
message, sent to `/forms/store/`, which saves what visitors send (admin:
**Form submissions**). To make your own, use a **Form** component with
method `post` and action `/forms/store/`, put each field inside its
**Label**, and give it a hidden field `form` (its name, such as `contact`).
With the bundled form plugin, the form is sent in the background and the
handler's message ("Thank you…", or what to correct) appears under the
form; without JavaScript, the page reloads with `?form=sent` or
`?form=error` (a hidden field `next` chooses the page instead).

Every POST form gets a hidden spam trap, and each visitor may send five
submissions in ten minutes. To be told of each submission by e-mail, fill
in **form notification e-mails** in **Site settings**. The admin's **Form
submissions** list shows what each visitor sent. For your own handling (send an email, add to a newsletter),
register a form handler; see [mcms.pages](../Packages/pages.md#forms).

## When something is wrong

If a data context fails (a typo in the source, a field that is not
allowed), the page still renders: visitors see the element without its
data, and the editor's canvas shows what went wrong. The server log has the
details under the `mcms.events` logger, with the same error id.
