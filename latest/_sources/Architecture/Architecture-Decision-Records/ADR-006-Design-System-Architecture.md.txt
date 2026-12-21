# ADR-006: Design System Architecture

- **Status:** Accepted
- **Date:** 2026-07-15

## Context

The Modular CMS requires a design system that is capable of defining the visual identity of an entire site independently of its content and component structure.

The design system must satisfy the following goals:

- Be completely JSON-driven.
- Use CSS-compatible properties and values.
- Compile exclusively to CSS.
- Support reusable design tokens.
- Support semantic design tokens.
- Support multiple themes.
- Support reusable component styles.
- Support responsive design.
- Support interactive states.
- Support animations and visual effects.
- Allow individual component instances to override their appearance.
- Ensure all style definitions share a single schema.
- Remain independent of application frameworks and rendering engines.

The design system should serve as the single source of truth for all visual presentation within the CMS.

CSS is the permanent styling and compilation target of MCMS. However, CSS shall not be used as the internal storage format or as the mechanism for style composition and resolution.

---

# Decision

A new package named **`mcms.design`** shall be introduced.

This package is responsible for representing, validating, resolving and compiling the design system.

The package shall compile exclusively to CSS.

It shall not contain any HTML rendering logic or DOM manipulation.

Rendering remains the responsibility of renderer packages.

---

# Architectural Principles

## 1. JSON First

The design system is represented entirely using JSON-compatible domain objects.

Style definitions use CSS-compatible property names and values.

CSS is the compilation target rather than the internal storage format.

This allows the design system to be manipulated, validated, resolved and edited independently of the CSS compilation process.

The package shall not depend on a particular application framework, frontend framework or rendering engine.

---

## 2. Single Style Schema

There shall exist only one Style schema throughout the framework.

The same Style object is used for:

- Component styles
- Component variants
- Theme definitions
- Instance overrides
- Responsive styles
- Interactive states

There shall be no specialised style schemas for these different use cases.

### Style Values

Style properties accept CSS-compatible values directly.

Values may be:

- Literal CSS values, such as `"16px"`, `"#ffffff"` or `"flex"`.
- CSS custom property references, such as `"var(--color-primary)"`.

Design token references are expressed using CSS custom property syntax.

The Style model does not require a separate value abstraction for individual style properties.

The `StyleValue` abstraction is reserved for representing and validating the values used in design token definitions.

New CSS properties and values do not require extending the `StyleValue` hierarchy.

---

## 3. Style Composition

Styles are composed through deterministic merging.

Each layer contributes additional information while preserving existing values unless explicitly overridden.

The merge order is:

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

The output of this process is a fully resolved Style object.

Style composition is independent of CSS generation. The resolver operates on Style definitions rather than generated CSS.

---

## 4. Recursive Styles

Styles may contain nested Style objects.

Examples include:

- Hover
- Focus
- Active
- Disabled
- Responsive breakpoints

This enables recursive merging without introducing additional style schemas.

Nested styles represent structural styling contexts that the CSS compiler translates into the appropriate selectors and media queries.

---

## 5. Design Tokens

Reusable design values are represented using tokens.

Examples include:

- Colors
- Spacing
- Typography
- Shadows
- Borders
- Radii
- Durations
- Easing functions

Tokens are defined using the `StyleValue` abstraction, which provides the typed representation of reusable design values.

Tokens are referenced throughout the design system using CSS custom property references:

```css
var(--token-reference)
```

Token definitions are compiled into CSS custom properties.

This allows styles to reference reusable values without duplicating their literal definitions.

Token references shall be resolved and validated as part of the design system resolution and compilation process.

---

## 6. Semantic Tokens

Semantic tokens represent meaning rather than implementation.

Examples include:

- Primary
- Secondary
- Success
- Warning
- Surface
- Text
- Background

Semantic tokens resolve to concrete design tokens.

This allows themes to redefine visual appearance without changing component definitions.

Semantic token references are represented through CSS custom properties, allowing the generated CSS to remain compatible with the token system.

---

## 7. Themes

A Theme represents a complete visual identity.

A theme contains:

- Design tokens
- Semantic tokens
- Component styles
- Global styles
- Animation definitions

A single theme should completely describe the appearance of an application.

Themes are resolved into a consistent set of design definitions before CSS compilation.

---

## 8. Components Are Presentation Agnostic

Components define structure and behaviour.

Components shall not define colours, typography, spacing or effects.

Visual presentation is delegated entirely to the design system.

Components may expose styling configuration and variants, but the actual visual definitions remain within the design system.

---

## 9. Instance Overrides

Individual component instances may override any portion of their resolved style.

Overrides use the same Style schema as every other style definition.

No separate override schema shall exist.

Instance overrides participate in the deterministic style composition process.

---

## 10. CSS Compilation

The design system compiles into CSS.

CSS is the sole compilation target of `mcms.design`.

Compilation may produce:

- CSS custom properties
- CSS selectors
- Media queries
- Pseudo selectors
- Keyframes
- Utility classes

The CSS compiler is responsible for translating resolved design definitions into valid CSS.

Style composition, token resolution and validation happen before CSS generation.

CSS generation is an implementation responsibility of the design system, while HTML generation and rendering remain outside its scope.

---

## Consequences

### Advantages

- Single mental model for all styling.
- Highly reusable style definitions.
- Consistent validation.
- Recursive merge algorithm.
- Strong separation of concerns.
- Theme switching becomes straightforward.
- Instance customisation remains simple.
- CSS-compatible style definitions.
- Direct compatibility between style values and generated CSS.
- Reduced complexity by limiting `StyleValue` to design tokens.
- Independence from application frameworks and rendering engines.

### Trade-offs

- The design system requires a style resolution phase before compilation.
- Style merging becomes a core responsibility of the package.
- CSS is generated rather than authored directly.
- The design system is intentionally tied to CSS as its styling language and compilation target.
- CSS-specific property semantics must be understood by the compiler where structural interpretation is required.

---

# Future Work

The following capabilities are expected to be introduced incrementally:

- Token inheritance
- Theme inheritance
- Component style inheritance
- Design validation rules
- Safe CSS compilation
- Runtime theme switching
- CSS optimisation
- Style caching
- Design editor integration
- Advanced CSS property and value validation