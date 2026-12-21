# mcms.data

Data binding: which data pages may read, how a node loads it, and how values
show it.

## Data sources

Register each model pages may read, with the fields they may use:

```python
from django.apps import AppConfig, apps


class BlogConfig(AppConfig):
    name = "blog"

    def ready(self) -> None:
        from blog.models import Post

        apps.get_app_config("mcms_data").data_registry.register(
            "posts",
            Post,
            fields=["title", "slug", "summary", "published_at", "author.name"],
            lookup_fields=["slug"],  # usable in a "lookup"
            queryset=lambda: Post.objects.filter(published=True),
            ordering=["-published_at"],  # when the query gives none
            max_limit=50,  # most records per query
        )
```

Pages see records through `Record`, which shows only the listed fields (and
`pk`). Dotted names (`author.name`) allow a field of a related object; for a
to-many relation (`tags.name`) the value is a list. Nothing else is
reachable: not other columns, not methods, not names starting with `_`.

## Data contexts

A node's data context loads data and names it for the node's subtree. A list
renders the node once per item; nothing (a lookup that found no record) renders
it not at all.

| Type | `source` |
| --- | --- |
| `Internal` | A registered source name, e.g. `posts` |
| `Json` | A `.json` file among the static files, e.g. `site/data/team.json` |
| `Context` | An expression for data an ancestor loaded, e.g. `--data.projects--` |
| `Search` | The search text, usually `--query.q--` (see [pages](pages.md#site-search)) |

## Queries

The context's `query` (all keys optional):

```json
{
  "filter": [{"field": "category", "op": "eq", "value": "news"}],
  "order": ["-published_at"],
  "limit": 6,
  "pagination": {"key": "posts", "per_page": 12},
  "lookup": {"field": "slug", "value": "--url.slug--"}
}
```

- `filter`: a list of conditions, or an object meaning "equals"
  (`{"category": "news"}`). Operators: `eq`, `ne`, `contains`, `icontains`,
  `in`, `gt`, `gte`, `lt`, `lte`, `isnull`.
- `order`: field names, `-` for descending.
- `pagination`: the page number comes from the `<key>_page` URL parameter. The
  result has `items` and `pagination` (`page`, `pages`, `per_page`, `total`,
  `has_next`, `has_previous`).
- `lookup`: one record whose field equals the value (database sources: a
  `lookup_fields` field).
- `required`: `true` makes the page a 404 when nothing is found or the query
  fails.

Other keys are kept in the stored query, for a project's own resolver, and
ignored by MCMS's queries (`unknown_query_keys()` lists them; the editor
reports them as `render.query_keys_ignored`).

Values may be expressions. For database sources every field must be allowed,
and values go to the ORM as parameters, never into SQL.

## Expressions

`--name.path--` in a component value: `--post.title--`, `--item--`,
`--posts.items.0.title--`, `--!post.published--` (negated). Text may mix
words and expressions: `By --post.author.name--`. Text with dashes and spaces
(`a -- b`) is just text. In content and attributes, every value is HTML-escaped.

Every page also has `url` (its path parameters, `--url.slug--`) and `query`
(the URL's query parameters, `--query.q--`).

A value that is only an expression keeps its type (a list, a number); in text,
a missing value (`None`) shows as nothing. Field validation skips data-bound
values when a page is saved; they are checked when the page renders.

## Development

```bash
uv run pytest tests/data
```
