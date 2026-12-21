# Adding components

MCMS ships 74 components: text, media, layout, navigation and form
elements. When a site needs an element they do not cover, add a component
of your own in Python. It then appears in the editor, is checked like the
built-in ones, and is styled by themes.

Components are added by developers, in code, so they are reviewed and
deployed like the rest of your project. (Plugins cannot add components; they
add templates, scripts and styles. See [Plugins](06-Plugins.md).)

## What a component is

A component describes one HTML element:

| Part | Meaning | Example |
| --- | --- | --- |
| `metadata` | Identifier, label, category and variants shown in the editor | `identifier="price"` |
| `html_tag` | The element's tag, or a `HTMLTagMap` choosing it from a field | `"data"` |
| `fields` | The values an editor fills in, as MCMS fields | `amount`, `currency` |
| `attribute_fields` | Which fields become HTML attributes (`{attribute: field}`) | `{"value": "amount"}` |
| `content_field` | The field written as the element's text | `"label"` |

Every component also gets the fields `id`, `no_translate` and (if it has
variants) `variant`.

## Example: a price tag

```python
# shop/components.py
from mcms.components.component import Component
from mcms.components.metadata import ComponentMetadata
from mcms.content.fields.numeric.decimal import DecimalField
from mcms.content.fields.string.text import TextField

PRICE = Component(
    metadata=ComponentMetadata(
        identifier="price",
        label="Price",
        description="A price, machine-readable for search engines.",
        category="content",
        variants=("large", "struck"),
    ),
    html_tag="data",
    fields={
        "amount": DecimalField(name="amount", required=True, minimum=0, default=0),
        "label": TextField(name="label", required=True, default="£0.00"),
    },
    attribute_fields={"value": "amount"},
    content_field="label",
)
```

Register it when your app starts:

```python
# shop/apps.py
from django.apps import AppConfig, apps


class ShopConfig(AppConfig):
    name = "shop"

    def ready(self) -> None:
        from shop.components import PRICE

        apps.get_app_config("mcms_components").component_registry.register_component(
            PRICE
        )
```

`shop` must come after `*MCMS_APPS` in `INSTALLED_APPS`. Restart the
server; **Price** is now in the editor's Components list, and renders as:

```html
<data id="…" value="12.50" class="price">£12.50</data>
```

## Fields

Fields come from `mcms.content.fields`: text, long and rich text, URL,
slug, email, code, numbers, choices, booleans, dates and times. They check
what editors enter and give the editor the right input (a URL box, a
number, a select). Options and rules are in
[mcms.content](../Packages/content.md).

Any value can instead be a data expression (`--product.price--`), checked
when the page renders.

URL attributes (`href`, `src`, `action`, …) never render values that would
run code (`javascript:` and the like), whatever the field type.

## Styling

The renderer gives the element the component's identifier as a class
(`price`), plus `price--large` for a variant. Themes style them by those
names: add `price` and `price--large` styles in the theme editor or the
theme's JSON. With no style, the element just inherits the page's text
styles.

Keep values in the theme, not in the component: a component describes what
an element *is*; the theme decides how it looks on each site.

## Templates for your component

To offer a ready-made arrangement (a product card with an image, a name and
a price), make a template: register a `TemplateDefinition` in your app's
`ready()` (see [mcms.templates](../Packages/templates.md#the-registry)), or
ship it as JSON in a plugin ([Plugins](06-Plugins.md#writing-a-plugin)).

## Changing a component later

Pages store the values of each element by field name. Adding an optional
field is always safe. Renaming or removing a field, making one required, or
removing a component leaves existing elements invalid: they are left out of
the page, and the editor shows a placeholder to fix them. Change components
the way you would change a model: add first, migrate content, then remove.
