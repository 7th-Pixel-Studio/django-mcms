# mcms.content

Field types: what a component value (or, later, a content attribute) can
hold, how a value is checked and converted, and how the editor shows it.
Fields know nothing about Django models: they describe values stored in
render trees (JSON).

## Field types

| Class | Identifier | Python type | Editor widget |
| --- | --- | --- | --- |
| `TextField` | `text` | `str` | text |
| `LongTextField` | `long_text` | `str` | textarea |
| `RichTextField` | `rich_text` | `str` | richtext |
| `URLField` | `url` | `str` | url |
| `SlugField` | `slug` | `str` | slug |
| `EmailField` | `email` | `str` | email |
| `ColorField` | `color` | `str` (`#RGB`, `#RGBA`, `#RRGGBB`, `#RRGGBBAA`) | color |
| `CodeField` | `code` | `str` | code |
| `BooleanField` | `boolean` | `bool` | checkbox |
| `IntegerField` | `integer` | `int` | number |
| `FloatField` | `float` | `float` | number |
| `DecimalField` | `decimal` | `Decimal` | number |
| `ChoiceField` | `choice` | type of the choices' values | select |
| `MultipleChoiceField` | `multiple_choice` | `list` | checkbox-group |
| `DictField` | `dict` | `dict` | object |
| `DateField` | `date` | `date` | date |
| `TimeField` | `time` | `time` | time |
| `DateTimeField` | `datetime` | `datetime` | datetime-local |

All are importable from `mcms.content.fields`. Every field takes `name`,
`label`, `required`, `default`, `unique` and `help_text`; the families add:

| Family | Options |
| --- | --- |
| Text | `max_length`, `min_length`, `strip` (default true), `allow_blank` (default true); `URLField(allow_relative_urls=True)` also accepts `/path`, `#anchor` and `mailto:` |
| Numbers | `minimum`, `maximum`; `DecimalField(max_digits=…, decimal_places=…)` |
| Choices | `choices=[Choice(value, label), …]` (at least one, distinct values); `MultipleChoiceField(minimum_items=…, maximum_items=…)` limits how many values are selected |
| Dates | `minimum`, `maximum` |

## Validation

`field.validate(value)` raises `FieldValidationError` with a message for the
user. In order:

1. **Required:** `None` is refused for a required field.
2. **Type:** the value must be of the field's Python type. `None` passes for
   an optional field, and a **data expression** (`--post.title--`) passes for
   any field: it is checked when the page renders (see
   [data](data.md#expressions)).
3. **The field's own rules:** lengths, URL or slug format, ranges, digits and
   decimal places (finite numbers only), valid choices, number of selected
   values.

`to_python(value)` converts input (text from a form, JSON) to the field's
type; `to_js(value)` gives the value for the browser (text is HTML-escaped).
`defn_serialize()` describes the configured field for the editor; choice
fields add `choices` (`{value: label}`) and `values` (the values with their
own types, since JSON keys are always text).

Components validate their values with these fields
([components](components.md)); values bound to data are skipped there.

## The registry

The `mcms_content` app keeps a `FieldRegistry` of every built-in field type:

```python
from django.apps import apps

registry = apps.get_app_config("mcms_content").field_registry
registry.create("integer", name="count", minimum=0)  # an IntegerField
```

Register your own field class (a `Field` subclass with a `metadata`
`FieldDefinition`) with `registry.register(MyField)`.

## Development

```bash
uv run pytest tests/content
```
