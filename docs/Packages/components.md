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
| `motion` | One of the theme's animations, or empty for none |
| `motion_trigger` | When it plays: `in-view` (default), `load` or `loop` |
| `motion_duration`, `motion_delay` | Optional, `600ms` or `0.6s` (empty: the theme's duration, no delay) |
| `plugin` | Optional: renders `data-mcms-plugin`, the hook a plugin's script looks for (`countdown`); plugin templates set it |
| `plugin_options` | Optional: renders `data-mcms-plugin-options`, text the plugin's script reads (`end=2027-01-01T00:00`); each plugin's README says what it accepts |

The editor shows the `motion` fields in their own **Animation** section; see
[mcms.design](design.md) and the [Themes guide](../Guides/03-Themes.md#animations).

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
| section | alt, inverse, hero |
| cluster | center, spread |
| paragraph | lead, muted |
| article | card |
| container | narrow, wide |
| alert, toast | info, success, warning, danger |
| badge | accent, success, warning, danger |

## Development

```bash
uv run pytest tests/components
```
