# mcms.templates

Templates are ready-made trees of components ("Hero — Split", "Pricing") that
editors add to a page or layout from the editor's **Templates** list. A
template is a `TemplateDefinition`: an identifier, a name, a kind, a
description and a `RenderTree` (ADR-012).

## Kinds

| Kind | Meaning |
| --- | --- |
| `component` | A composed component (a card, a testimonial) |
| `section` | A page section made of several components |
| `page` | The starting structure of a whole page |
| `layout` | A part only layouts use: offered (and accepted) only in the layout editor |

Apart from `layout`, the kind describes intent only; every template is added
the same way.

## Built-in templates

| Identifier | Name | Kind |
| --- | --- | --- |
| `hero-centered` | Hero — Centered | section |
| `hero-split` | Hero — Split | section |
| `content-two-column` | Content — Two Column | section |
| `cta-centered` | CTA — Centered | section |
| `cta-split` | CTA — Split | section |
| `feature-cards` | Feature Cards | section |
| `testimonials` | Testimonials | section |
| `pricing` | Pricing | section |
| `contact-form` | Contact Form | section |
| `search-box` | Search Box | component |
| `search-results` | Search Results | section |
| `header-basic` | Header — Basic | section |
| `header-hero` | Header — Hero | section |
| `footer-basic` | Footer — Basic | section |
| `landing-page` | Landing Page | page |
| `page-navigation` | Page Navigation | section |
| `layout-content` | Layout Data Content | layout |

Every built-in template is checked against the built-in components (a test),
so each can be added in the editor. After adding **Page Navigation**, set the
buttons' `data-key` to the pagination key of the data context and bind
`data-total` to its number of pages (`--posts.pagination.pages--`), and the
**Current Page**'s `content` to, for example,
`--posts.pagination.page-- of --posts.pagination.pages--`.

**Layout Data Content** is an `empty` node with `layout-content` set: where
pages go in a layout ([mcms.layouts](layouts.md#the-content-node)).

Plugins add templates too; the editor lists them as `<plugin>/<template>`
([plugins](plugins.md#templates)).

## The registry

The `mcms_templates` app keeps a `TemplateRegistry` of the built-in templates:

```python
from django.apps import apps

registry = apps.get_app_config("mcms_templates").template_registry
registry.register_template(my_template)  # validated first
tree = registry.get("pricing").instantiate()  # a copy with new node ids
```

`validate_template` checks the identifier, name, kind and tree;
`TemplateValidationError` says what is wrong.

## JSON

`TemplateSerializer` reads and writes templates as JSON (the format of plugin
templates):

```json
{
  "identifier": "example_card",
  "name": "Example card",
  "kind": "component",
  "description": "",
  "tree": {"version": 1, "tree": {"id": "…", "component_id": "container", "children": []}}
}
```

`tree` is a serialized `RenderTree`, as an object or as a JSON string (what
`to_json` writes). `from_json` raises `TemplateValidationError` for invalid
JSON, a missing or mistyped key, an unknown kind, or an invalid tree.

## Development

```bash
uv run pytest tests/templates
```
