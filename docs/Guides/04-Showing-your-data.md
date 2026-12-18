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
2. Select the article. Under **Data Context**, set **Type** `Internal`,
   **Source** `posts` and **Context** `post`. Under **Query**, use
   **+ Add property** for `limit`, type *Number*, value `10`.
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

In the **Query** editor that is a property `lookup` of type *Object* (with
`field` = `slug` and `value` = `--url.slug--` inside it) and a property
`required` of type *Boolean*, ticked.

With `required`, a slug that matches no post is a 404. Inside, use
`--post.title--`, `--post.body--` and so on.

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

`filter` and `order` are lists: in the **Query** editor, give them the type
*List* and type the list as JSON. The box is outlined in red, and nothing is
saved, until the JSON is a valid list.

For pages of results, load the data once on an outer element and repeat an
inner one:

1. On the outer element (a **Container**): type `Internal`, source `posts`,
   context `posts`, then tick **Pagination**. **Key** (default: the context's
   name, `posts`) and **Per Page** appear. The context now holds `items` and
   `pagination`.
2. On the article inside it: type `Context`, source `--posts.items--`,
   context `post`. The article is drawn once per post of the current page.
3. Add the **Page Navigation** template inside the outer element. Set its
   buttons' `data-key` to `posts` and `data-total` to
   `--posts.pagination.pages--`.

The page number comes from the URL: `/blog/?posts_page=2`. All operators
and options are in [mcms.data](../Packages/data.md#queries).

## Data from a JSON file

For small, rarely changing lists (a team, opening hours), a data context of
type `Json` reads a JSON file among your static files, such as
`site/data/team.json`. No model or registration is needed.

## Site search

Publishing a page stores its text for search. A search page needs:

1. a form (method GET) with a text field named `q` whose action is the
   search page's path, for example in the layout's header;
2. on the search page, an element with a data context of type `Search`,
   source `--query.q--`, context `result`, and inside it
   `--result.title--`, `--result.excerpt--` and a link to `--result.path--`.

On PostgreSQL results are ranked by full-text search; on other databases
every word must match. After an upgrade, `python manage.py mcms_reindex`
rebuilds the search text.

## Forms

A **Form** component with method `post` and action `/forms/store/` saves
what visitors send (admin: **Form submissions**). Give it a hidden field
`form` (its name, such as `contact`) and a hidden field `next` (where to go
afterwards). For your own handling (send an email, add to a newsletter),
register a form handler; see [mcms.pages](../Packages/pages.md#forms).

## When something is wrong

If a data context fails (a typo in the source, a field that is not
allowed), the page still renders: visitors see the element without its
data, and the editor's canvas shows what went wrong. The server log has the
details under the `mcms.events` logger, with the same error id.
