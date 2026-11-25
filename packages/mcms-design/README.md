# MCMS Design

`mcms_design` defines the visual design system for MCMS. It represents themes, tokens, styles, responsive rules, interaction states, and animations as structured, JSON-compatible domain definitions, then compiles the resolved design system to CSS.

CSS is the permanent styling language and the sole compilation target.

## Responsibilities

- Define the `Theme`, `Style`, token, and `StyleValue` concepts.
- Load and export JSON-compatible theme definitions.
- Validate design tokens and supported style values.
- Resolve style composition and token references.
- Compile resolved design definitions into CSS.
- Support semantic tokens, component styles, global styles, responsive styles, interaction states, and animations.
- Support component-instance style overrides using the same `Style` schema.

The package does not render HTML or manipulate the DOM.

## Core design decisions

### One Style schema

The same `Style` schema is used for component styles, variants, theme styles, responsive styles, interaction states, and instance overrides.

Style properties accept CSS-compatible literal values or CSS custom-property references such as:

```css
var(--color-text-primary)
```

`StyleValue` is reserved for typed design-token values. It is not a wrapper for every CSS property value.

### Semantic and atomic tokens

Tokens describe purpose rather than primitive scale positions. For example:

```text
color.text.primary
color.surface.primary
component.button.radius
motion.transition.normal
```

Each token is atomic and does not reference another token. Dotted token identifiers are converted deterministically to CSS custom-property names, for example:

```text
color.text.primary
        |
        v
--color-text-primary
```

### Style composition

Style layers are merged in a deterministic order:

```text
Base Style
    ↓
Theme Style
    ↓
Variant Style
    ↓
Instance Override
    ↓
Resolved Style
```

Nested styles support structural contexts such as hover, focus, active, disabled, and responsive breakpoints.

### Restricted CSS value language

The theme uses a deliberately restricted CSS subset. The ADR specifies hexadecimal color values, supported typed value categories and CSS units, and `var()` as the only permitted CSS function within theme values. Arbitrary CSS functions such as `calc()`, `clamp()`, `rgb()`, and gradients are outside that restricted language.

Responsive design is mobile-first and fluid-first. Responsive overrides should describe meaningful structural changes rather than define every dimensional value at every breakpoint.

## Theme structure

A theme is organized around:

```json
{
  "metadata": {},
  "tokens": {},
  "styles": {},
  "animations": {}
}
```

The base theme defines the global design language and predefined component styles. Component-instance overrides are applied separately.

## Resolution and compilation

```text
Theme / Style definitions
        |
        v
StyleResolver
        |
        | composition and token validation
        v
Resolved design definitions
        |
        v
CSSCompiler
        |
        v
CSS
```

Token references are validated and emitted as CSS custom properties. Valid `var(...)` references are preserved in generated CSS so the browser can apply the variables at runtime, including when the active theme changes.

## Architectural integrations

| Package / system | Relationship |
|---|---|
| `mcms_core` | Shared registry and exception infrastructure |
| Host application | Supplies theme selection and generated CSS integration |

## Application configuration

This package contains manager; which contains the importer, exporter, css compiler and style resolver. It also contains a serializer registry which contains the Converters for each token Type from MCMS StyleValues to CSS and vice Versa.

## Dependencies

### Architectural integrations

The design package is intentionally independent of application frameworks and rendering engines. Its output is CSS. It should not take on HTML rendering or DOM responsibilities.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest packages/mcms-design/tests
```

Run Ruff and mypy using the repository's configured commands.
