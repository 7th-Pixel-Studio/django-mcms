# Themes

A theme is everything about how a site looks: colours, type, spacing,
corners, shadows, and the styles of each component. Pages and layouts never
contain colours or sizes of their own; they use the theme's.

## How a theme is built

| Part | What it is | Example |
| --- | --- | --- |
| **Tokens** | Named values with a role, shared by all styles | `color.accent` = `#2563EB`, `space.lg` = `1.5rem` |
| **Styles** | CSS properties for a component, by its identifier | `button`: `background-color: var(--color-accent)` |
| **Variants** | Extra styles for a component's named looks | `button--secondary` |
| **States** | `:hover`, `:focus-visible` and the like, inside a style | `button` › hover |
| **Breakpoints** | Screen widths where styles change (mobile first) | `md` = `(min-width: 48rem)` |

Every theme has the same 51 role tokens (`color.text`, `color.surface`,
`font.size-lg`, `radius.md`…), so any theme can replace any other without
changing a page. Styles refer to tokens with `var(--group-name)`.

Values are deliberately limited: hex colours (`#RRGGBB`, or `#RRGGBBAA` for
transparency), lengths with units, `var()` and `clamp()`. There is no way to
put arbitrary CSS, `url()` or scripts into a theme.

The full format is in [mcms.design](../Packages/design.md) and
[ADR-008](../Architecture/Architecture-Decision-Records/ADR-008-Theme-Definition.md).

## Start from a baseline

Six baseline themes ship with MCMS. Each meets WCAG AA contrast for text,
links and buttons.

```bash
python manage.py mcms_seed list
python manage.py mcms_seed load baseline-editorial --activate-theme
```

| Bundle | Look |
| --- | --- |
| `baseline-business` | Navy text, blue accent, crisp cards |
| `baseline-editorial` | Serif type, warm paper, narrow reading measure |
| `baseline-portfolio` | Dark, bold headings, square corners, yellow accent |
| `baseline-product` | Violet accent, rounded corners, soft depth |
| `baseline-community` | Green accent, round buttons, larger text |
| `baseline-minimal` | Black on white, system fonts, no shadows |

Each bundle also adds a home page showing every component and variant in
that theme: a quick way to compare them.

## Make it yours

1. In the admin, **MCMS Design › Themes**, use **Clone** on the theme closest
   to what you want, and give the copy its own identifier and name.
2. **Edit with MCMS** opens the theme editor. The preview shows the theme as
   you change it, on the **sample page** (every component in every variant)
   or, chosen in **Preview on**, on any page of your sites.
3. Change **tokens** first: the accent colour, the fonts, the base size.
   Because styles use tokens, a token change runs through the whole site.
4. Change **styles** only where a component should look different from what
   the tokens give it. The value fields suggest fitting tokens as you type.
5. **Save**. Until then, changes stay in the editor (undo works as on pages).

Which theme a site uses: **MCMS Sites › Site settings › Theme**; empty means
the theme marked **Active** in the themes list (the **Active (default)**
column; ticking **Active** on one theme unticks the others).

Themes are shared by every site in the installation. To change one site's
look only, clone the theme and choose the copy for that site.

## Keep a theme in your repository

A theme can live as a JSON file in a seed bundle of your own, loaded with
`mcms_seed` (see [mcms.design](../Packages/design.md#baseline-themes)).
Copy a baseline bundle's `theme.json`, change its identifier and name, then
check it:

```bash
python manage.py mcms_theme check path/to/theme.json
python manage.py mcms_theme check            # every theme in the database
```

The checker reports missing role tokens, tokens of the wrong type, values
that are not allowed, bad breakpoints, and styles that extend styles that do
not exist, each with its place in the JSON. Themes with errors are refused
wherever they are loaded. (Contrast is not checked automatically: check
text and button colours with a contrast tool when you change them.)

## Component looks (variants)

Components with variants (button, link, section, card, alert, badge…) offer
them in the editor's properties. The element gets an extra class
(`button button--secondary`), which the theme styles under that name. The
list per component is in [mcms.components](../Packages/components.md).
