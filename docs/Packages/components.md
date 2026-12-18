# mcms.components

Components describe the HTML elements pages are built from: their tag, fields,
which fields become attributes and which is the content. The renderer
(`mcms.render`) turns them into HTML; themes (`mcms.design`) style them by
their identifier (`.button`).

## Fields every component has

| Field | Effect |
| --- | --- |
| `id` | The node's id, rendered as the `id` attribute |
| `no_translate` | "Do not translate": renders `translate="no"`, so browser and online translators leave the text alone (brand names, code, addresses) |
| `variant` | Only on components with variants: one of them, or empty for the default |

## Variants

A component lists named looks in its metadata:

```python
ComponentMetadata(
    identifier="button", label="Button", variants=("secondary", "ghost", "danger")
)
```

The editor offers them as a choice. The element gets an extra class,
`button button--secondary`, which themes style under the style name
`button--secondary`. Built-in variants:

| Component | Variants |
| --- | --- |
| button | secondary, ghost, danger |
| link | button, subtle |
| section | alt, inverse |
| article | card |
| container | narrow, wide |
| alert, toast | info, success, warning, danger |
| badge | accent, success, warning, danger |

## Development

```bash
uv run pytest tests/components
```
