# ADR-008: Semantic Token-Based Theme Definition and Restricted CSS Values

- **Status:** Accepted; amended 2026-12-17 (see "Amendment 1" below, which takes precedence)
- **Date:** 2026-07-22
- **Decision Owners:** 7th Pixel Studio
- **Scope:** `mcms.design`
- **Related Components:** `Theme`, `Token`, `Style`, `StyleResolver`, `JSONLoader`, `JSONExporter`

---

## Amendment 1 (2026-12-17, M4)

Where this amendment and the original text disagree, the amendment applies.

1. **Tokens are shared roles, not per-component values.** A theme defines a
   fixed set of 51 role tokens (`mcms.design.roles.ROLE_TOKENS`) in nine groups:
   `color` (19: text, text-muted, text-inverse, link, link-hover, page, surface,
   surface-alt, overlay, border, border-strong, focus, accent, accent-hover,
   on-accent, success, warning, danger, info), `font` (13: three families,
   six sizes sm–3xl, two weights, two line heights), `space` (xs–2xl), `size`
   (control-height, icon), `radius` (sm, md, lg, full), `border` (width),
   `shadow` (sm, lg), `motion` (duration, easing) and `layout`
   (content-width, reading-width). Components share them: a button and a card
   both use `--radius-md`. Tokens such as `button.radius` are no longer used.
   A theme may add tokens; the checker warns so typos are noticed.
2. **CSS names** are `--<group>-<name>`: `--color-accent`, `--space-2xl`.
   Name segments after the group may start with a digit.
3. **`clamp()` is allowed** for length tokens and values:
   `clamp(min, preferred, max)` with lengths (the preferred value may be
   `Nvw + Nrem`). `var()` remains allowed. Other functions that produce
   colours or fetch resources are not.
4. **No `rgb()`/`rgba()`/`hsl()`**: colours are hexadecimal, `#RGB`, `#RGBA`,
   `#RRGGBB` or `#RRGGBBAA`; transparency uses the eight-digit form
   (`rgba(0, 0, 0, 0.5)` becomes `#00000080`).
5. **Breakpoints** are mobile-first `min-width` queries that do not overlap.
   The standard set is sm 40rem, md 48rem, lg 64rem, xl 80rem, 2xl 96rem; a
   theme may declare its own, which are compiled in the order declared.
6. **Animations** are keyframes in the theme (`"animations"`), compiled to
   `@keyframes`. Elements choose one (Amendment 2).
7. **Enforcement.** The theme checker (`mcms.design.checker`,
   `manage.py mcms_theme check`) verifies the role tokens, the value language,
   that every `var()` names a token, that `extends` and breakpoints exist,
   and that no value contains `;`, `{`, `}`, `<`, `>`, `\`, `url()` or
   `expression()`. Importing a theme with errors is refused.

---

## Amendment 2 (M8, 0.2.0): effects and element motion

1. **Effects** are named styles in the theme (`"effects": {"lift": {...}}`):
   properties, states and responsive rules, without `extends` or effects of
   their own. Each compiles to `.effect-<name>`. A style lists effects
   (`"effects": ["glass"]`); they are merged under its own properties. An
   element's style lists them too, and the element gets the classes.
2. **Element motion**: every component has the fields `motion` (an
   animation name), `motion_trigger` (`in-view`, `load`, `loop`),
   `motion_duration` and `motion_delay`. The renderer writes them as the
   class `mcms-motion`, `data-mcms-motion` and CSS custom properties; the
   theme's CSS plays the animation and the bundled `mcms_motion` plugin
   starts `in-view` ones. Without JavaScript the animation plays on load.
3. **Reduced motion** is part of every theme's CSS: with
   `prefers-reduced-motion: reduce`, animations and transitions finish at
   once.
4. **Optional tokens** (`mcms.design.roles.OPTIONAL_TOKENS`): known, typed,
   not required: `motion.duration-entrance`, `motion.easing-entrance`,
   `motion.distance`, `shadow.md`.
5. **Document base**: every theme's CSS starts with `box-sizing`, no body
   margin, heading sizes by level from `font.size-*`, and fitting pictures;
   the `body` style also applies to `<body>`. Since 0.3.1 it also keeps
   elements with the `hidden` attribute hidden (`display: none !important`,
   except `hidden="until-found"`), so scripts can hide any element whatever
   the theme's styles.

## 1. Context

The `mcms.design` package requires a comprehensive theme system capable of defining the visual language used by the Modular CMS.

The theme must support:

- colors
- typography
- spacing
- sizing
- layout
- component dimensions
- borders
- radii
- shadows
- transitions
- interaction states
- responsive behavior
- animations
- predefined component styles

The theme is intended to provide a coherent and editable design system for predefined CMS components.

It is not intended to become:

- a general-purpose CSS framework
- a utility-class framework
- a Tailwind-like primitive design system
- a CSS preprocessor
- a general CSS expression language

The theme must therefore provide enough flexibility for component styling while remaining predictable, portable, easy to validate, and straightforward to export into CSS.

---

## 2. Decision

The theme will use:

1. **Semantic tokens**
2. **Atomic token values**
3. **CSS custom-property references through `var()`**
4. **A restricted CSS value subset**
5. **Hexadecimal color values exclusively**
6. **Direct style identifiers as component class identifiers**
7. **Mobile-first responsive styles with fluid units where appropriate**

The central model is:

```text
Semantic Token
      ↓
CSS Custom Property
      ↓
Component Style
      ↓
Generated CSS
```

For example:

```text
Token:
color.text.primary
        ↓
CSS Variable:
--color-text-primary
        ↓
Style:
color: var(--color-text-primary)
        ↓
Generated CSS:
color: var(--color-text-primary);
```

---

## 3. Semantic Tokens

The theme will use semantic tokens as its public design-system API.

Tokens describe the purpose or role of a value rather than its primitive magnitude.

### Preferred

```text
color.text.primary
color.surface.primary
color.border.default

typography.font.size.body
typography.font.weight.heading

layout.page.content.max.width
layout.sidebar.width

component.button.radius
component.card.padding

interaction.focus.ring.width
motion.transition.normal
elevation.card
```

### Discouraged

```text
gray-900
gray-100
spacing-4
radius-lg
font-size-xl
shadow-md
```

The design system must not expose a primitive token scale merely for the purpose of recreating a utility-first CSS framework.

---

## 4. Atomic Token Values

Every token must be an independent atomic value.

A token must not reference another token.

### Valid

```json
{
  "color.text.primary": {
    "type": "color",
    "value": "#111827"
  },
  "color.surface.primary": {
    "type": "color",
    "value": "#FFFFFF"
  }
}
```

### Invalid

```json
{
  "color.text.primary": {
    "type": "token",
    "value": "color.gray.900"
  }
}
```

The theme must not require token dependency resolution.

The intended loading model is:

```text
JSON
  ↓
Token
  ↓
CSS Custom Property
```

rather than:

```text
JSON
  ↓
Token
  ↓
Referenced Token
  ↓
Resolved Token
  ↓
CSS Custom Property
```

This makes token loading deterministic and avoids unnecessary runtime dependency graphs.

---

## 5. CSS Custom Properties

Tokens are exposed to CSS using custom properties.

A canonical dotted token identifier:

```text
color.text.primary
```

is converted to:

```css
--color-text-primary
```

The conversion is deterministic:

```text
.
↓
-
```

The canonical token identifier remains:

```text
color.text.primary
```

while the CSS representation becomes:

```text
--color-text-primary
```

The domain model therefore remains independent of CSS naming conventions.

---

## 6. Restricted CSS Value Language

The theme does not support arbitrary CSS values.

The theme uses a deliberately restricted subset of CSS values.

The purpose of this restriction is to ensure that:

- values can be validated consistently
- values remain portable
- JSON serialization remains predictable
- CSS generation does not require a CSS expression parser
- theme values remain easy to understand
- the design system does not become a CSS preprocessor

---

## 7. CSS Functions

The only permitted CSS function is:

```css
var(...)
```

### Valid

```css
var(--color-text-primary)
```

### Invalid

```css
calc(100% - 2rem)
clamp(1rem, 4vw, 4rem)
min(100%, 40rem)
max(1rem, 2vw)
rgb(255 255 255)
rgba(0, 0, 0, 0.5)
hsl(...)
linear-gradient(...)
url(...)
```

The following rule applies:

> Any CSS function other than `var()` is invalid within the theme.

This restriction applies to both:

- token values
- style property values

---

## 8. Color Representation

All colors must be represented using hexadecimal notation.

Supported forms are:

```text
#RGB
#RGBA
#RRGGBB
#RRGGBBAA
```

The preferred representation is:

```text
#RRGGBB
```

or, when alpha is required:

```text
#RRGGBBAA
```

### Valid

```text
#FFFFFF
#111827
#2563EB
#00000080
```

### Invalid

```text
rgb(255 255 255)
rgba(0, 0, 0, 0.5)
hsl(220 20% 10%)
hsla(...)
```

The keyword:

```text
transparent
```

is also not used as a color representation.

Transparency must be represented using an eight-digit hexadecimal color.

Example:

```text
#00000080
```

---

## 9. Supported CSS Value Categories

The theme supports typed values such as:

```text
Color
Length
Duration
Angle
Number
Integer
String
Boolean
```

The exact type system is represented by `StyleValue` implementations.

Examples:

### Color

```text
#FFFFFF
#111827
#00000080
```

### Length

```text
1rem
1.5rem
2px
100%
80rem
65ch
```

### Duration

```text
100ms
200ms
1s
```

### Angle

```text
0deg
90deg
180deg
```

### Number

```text
0
0.5
1
1.5
```

### String

```text
flex
block
solid
pointer
```

The type system is responsible for validating values where a value has a known semantic type.

---

## 10. CSS Units

The design system may support CSS length units, including:

```text
px
rem
em
%
vw
vh
dvw
dvh
ch
ex
```

The preferred units are:

```text
rem
em
%
```

These units are preferred because they allow values to respond naturally to:

- user font-size preferences
- inherited font-size changes
- container dimensions
- relative layout sizing

Viewport units may be used where appropriate, but should not be used to create unnecessary breakpoint-specific behavior.

---

## 11. Responsive Design

The theme follows a mobile-first and fluid-first design philosophy.

The base style represents the default layout.

Responsive styles are reserved for meaningful structural changes.

Examples include:

- changing a row into a column
- changing grid structure
- moving a sidebar
- changing navigation visibility
- changing component layout modes

Responsive overrides should not be used merely to define every dimensional value at every breakpoint.

### Base style

```json
{
  "properties": {
    "padding": "1rem"
  }
}
```

### Structural responsive override

```json
{
  "responsive": {
    "md": {
      "properties": {
        "flex-direction": "row"
      }
    }
  }
}
```

The design system intentionally avoids relying on CSS functions such as:

```css
clamp()
calc()
min()
max()
```

for fluid interpolation.

Where a value must change significantly across viewport sizes, a responsive style override should be used instead.

---

## 12. Styles May Use Tokens or Direct Values

A style may reference a CSS custom property:

```json
{
  "color": "var(--color-text-primary)"
}
```

A style may also use a direct value:

```json
{
  "display": "flex"
}
```

This is intentional.

Tokens represent reusable design decisions.

Direct values represent local CSS behavior or structural declarations.

The theme therefore does not require every style property to be represented as a token.

---

## 13. Style Identifiers and CSS Classes

Style identifiers directly become CSS class identifiers.

Example:

```text
header
navbar
sidebar
button
card
modal
```

become:

```css
.header
.navbar
.sidebar
.button
.card
.modal
```

No unnecessary prefix is added.

The following forms are intentionally avoided:

```text
mcms-header
mcms-button
component-button
mcms-component-button
```

The system is designed around predefined CMS components, so an additional semantic-role namespace is unnecessary.

---

## 14. Base Theme and Component Overrides

The base theme defines the global design system and predefined component styles.

The base theme should not contain instance-specific overrides.

Component-specific overrides are applied separately to the component instance.

Conceptually:

```text
Base Theme
    ↓
Global CSS
    ↓
Component Style
    ↓
Component Instance Override
```

This mirrors the CSS model in which a component may override inherited or global styles by applying more specific declarations directly to itself.

The base theme therefore defines:

```text
Global design language
Predefined component classes
Default states
Default responsive behavior
```

while component instances may define:

```text
Local property overrides
Local style values
Local token references
```

---

## 15. Theme Structure

The theme is divided into:

```text
metadata
tokens
styles
animations
```

Conceptually:

```json
{
  "metadata": {},
  "tokens": {},
  "styles": {},
  "animations": {}
}
```

### Metadata

Defines:

- theme identity
- theme name
- version
- schema version
- responsive strategy
- CSS generation strategy
- supported states

### Tokens

Define semantic design values.

### Styles

Define predefined component and layout styles.

### Animations

Define reusable animation definitions.

---

## 16. Token Categories

The default theme may organize semantic tokens into domains such as:

```text
color
typography
spacing
layout
component
shape
border
interaction
elevation
motion
layer
```

These categories are semantic domains rather than primitive value scales.

For example:

```text
component.button.radius
```

is preferred over:

```text
radius.medium
```

and:

```text
color.text.primary
```

is preferred over:

```text
gray.900
```

---

## 17. Token Naming

Token identifiers must describe intended usage.

### Preferred

```text
color.text.primary
color.surface.primary
color.border.default

layout.page.content.max.width
layout.sidebar.width

component.button.height
component.button.radius

interaction.focus.ring.width
motion.transition.normal
```

### Discouraged

```text
gray.900
spacing.4
blue.600
radius.large
shadow.medium
```

A token should be introduced when the value represents a reusable design decision.

Not every literal CSS value requires a token.

---

## 18. Consequences

### Positive Consequences

- The theme communicates design intent.
- The system avoids becoming Tailwind-like.
- Token loading remains simple and deterministic.
- Token dependency resolution is unnecessary.
- CSS generation is straightforward.
- Values can be validated before CSS generation.
- Color handling is consistent.
- CSS functions cannot introduce hidden computation.
- Responsive behavior remains explicit.
- Semantic tokens can be changed without rewriting component styles.
- Direct style values remain available for structural declarations.

### Negative Consequences

- Token naming requires discipline.
- The system does not support arbitrary CSS expressions.
- Some complex CSS layouts require explicit responsive overrides.
- The theme cannot directly use modern CSS functions such as `clamp()` or `calc()`.
- Some CSS features may require future extensions to the value system.
- Semantic token vocabulary may grow as more predefined components are added.

---

## 19. Rejected Alternatives

### 19.1 Primitive Token Scales

Rejected:

```text
gray-900
spacing-4
radius-lg
font-size-xl
```

Reason:

This exposes implementation details and creates a utility-framework-like system.

---

### 19.2 Token-to-Token References

Rejected:

```text
color.text.primary → color.gray.900
```

Reason:

This introduces unnecessary dependency resolution.

Every token must be atomic.

---

### 19.3 Arbitrary CSS Functions

Rejected:

```css
clamp(...)
calc(...)
min(...)
max(...)
rgb(...)
hsl(...)
```

Reason:

The theme should use a restricted, predictable CSS value language.

The only permitted CSS function is:

```css
var(...)
```

---

### 19.4 Non-Hexadecimal Colors

Rejected:

```css
rgb(...)
rgba(...)
hsl(...)
hsla(...)
transparent
```

Reason:

The theme should use one canonical color representation.

Hexadecimal is selected as the canonical format, with eight-digit hexadecimal values supporting alpha transparency.

---

### 19.5 Breakpoint-Heavy Token Definitions

Rejected:

```text
page.padding:
  sm: ...
  md: ...
  lg: ...
```

Reason:

This creates unnecessary theme complexity.

Responsive styles are reserved for meaningful structural changes.

---

### 19.6 CSS Selector Abstraction

Rejected:

```text
semantic.button
component.button
selector.button
```

Reason:

Style identifiers directly represent predefined component classes.

---

## 20. Result

The `mcms.design` theme is a semantic, typed, restricted design system.

Its core model is:

```text
Semantic Token
      ↓
CSS Custom Property
      ↓
Style
      ↓
Predefined Component Class
      ↓
Generated CSS
```

The theme uses:

```text
Semantic token names
Atomic token values
Hexadecimal colors
Relative CSS units
Direct CSS custom-property references
var() as the only CSS function
Explicit responsive overrides
```

The theme deliberately does not attempt to become:

```text
A primitive design scale
A Tailwind-like utility framework
A CSS preprocessor
A general CSS expression engine
```

The design system prioritizes:

```text
Semantic meaning
Predictability
Validation
Portability
CSS compatibility
Runtime simplicity
```
