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
  become `:hover` etc.; `responsive` keys are breakpoint names. States are
  limited to `mcms.design.checker.STATES` (hover, focus, focus-visible,
  focus-within, active, visited, disabled, checked, invalid,
  placeholder-shown, first-child, last-child, empty, target), because a
  state's name becomes part of a CSS selector.
- **Breakpoints** default to sm 40rem, md 48rem, lg 64rem, xl 80rem,
  2xl 96rem (min-width, mobile first).
- **Values**: hex colours (`#RRGGBBAA` for transparency), lengths with units,
  `var()` and `clamp()`; no `rgba()`, `url()` or CSS syntax characters.

## Baseline themes

Six themes ship with MCMS as seed bundles, each with a sample layout and home
page showing every variant. All pass the checker and meet WCAG AA contrast
(4.5:1) for text, links and buttons.

| Bundle | Look |
| --- | --- |
| `baseline-business` | Navy text, blue accent, crisp cards |
| `baseline-editorial` | Serif type, warm paper, narrow reading measure |
| `baseline-portfolio` | Dark, bold headings, square corners, yellow accent |
| `baseline-product` | Violet accent, rounded corners, soft depth |
| `baseline-community` | Green accent, round buttons, larger text |
| `baseline-minimal` | Black on white, system fonts, no shadows |

```bash
uv run python manage.py mcms_seed list
uv run python manage.py mcms_seed load baseline-editorial --site example.com --activate-theme
```

A bundle adds a theme, a layout `main` and a home page at `/`; on a site that
already has those, they are skipped. To start your own theme, copy a
bundle's `theme.json`, change its identifier and name, and adjust the tokens.

## Checking themes

```bash
uv run python manage.py mcms_theme check                       # every stored theme
uv run python manage.py mcms_theme check path/to/theme.json    # a file
uv run python manage.py mcms_theme check studio-light --errors-only
```

Importing a theme (admin, editor, seed bundles) runs the same checker and
refuses themes with errors.

An element's own style (set in the page editor) is checked with the same
rules by `check_element_style()`, when it is saved and again when it is
rendered; tokens, breakpoints and `extends` are not checked there, since the
theme is not known (an unknown one has no effect).

## Development

```bash
uv run pytest tests/design
```
