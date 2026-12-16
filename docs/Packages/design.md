# mcms.design

Themes: role tokens, styles, breakpoints and animations, compiled to CSS.
See [ADR-008](../Architecture/Architecture-Decision-Records/ADR-008-Theme-Definition.md)
(with Amendment 1).

## A theme

```json
{
  "metadata": {
    "identifier": "studio-light",
    "name": "Studio Light",
    "responsive": {"breakpoints": {"md": "(min-width: 48rem)"}}
  },
  "tokens": {
    "color": {"accent": {"type": "color", "value": "#2563EB"}},
    "font": {"size-3xl": {"type": "length", "value": "clamp(2rem, 4vw + 1rem, 3.5rem)"}}
  },
  "styles": {
    "button": {
      "properties": {"background-color": "var(--color-accent)", "border-radius": "var(--radius-md)"},
      "states": {"hover": {"properties": {"background-color": "var(--color-accent-hover)"}}},
      "responsive": {"md": {"properties": {"padding-inline": "var(--space-lg)"}}}
    }
  },
  "animations": {"fade-in": {"from": {"opacity": "0"}, "to": {"opacity": "1"}}}
}
```

- **Tokens**: the 51 role tokens of `mcms.design.roles.ROLE_TOKENS` are
  required (the example shows two). CSS names are `--<group>-<name>`.
- **Styles** are named after components (`button`, `card`, `heading`) and
  compiled to `.button { … }`. `extends` copies another style; `states`
  become `:hover` etc.; `responsive` keys are breakpoint names.
- **Breakpoints** default to sm 40rem, md 48rem, lg 64rem, xl 80rem,
  2xl 96rem (min-width, mobile first).
- **Values**: hex colours (`#RRGGBBAA` for transparency), lengths with units,
  `var()` and `clamp()`; no `rgba()`, `url()` or CSS syntax characters.

## Checking themes

```bash
uv run python manage.py mcms_theme check                       # every stored theme
uv run python manage.py mcms_theme check path/to/theme.json    # a file
uv run python manage.py mcms_theme check studio-light --errors-only
```

Importing a theme (admin, editor, seed bundles) runs the same checker and
refuses themes with errors.

## Development

```bash
uv run pytest tests/design
```
