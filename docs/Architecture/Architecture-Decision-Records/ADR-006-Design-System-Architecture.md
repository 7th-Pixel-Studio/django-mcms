# ADR: Design System Architecture

- **Status:** Accepted
- **Date:** 2026-07-15

## Context

The Modular CMS requires a design system that is capable of defining the visual identity of an entire site independently of its content and component structure.

The design system must satisfy the following goals:

- Be completely JSON-driven.
- Be independent of CSS while remaining capable of compiling to CSS.
- Support reusable design tokens.
- Support semantic design tokens.
- Support multiple themes.
- Support reusable component styles.
- Support responsive design.
- Support interactive states.
- Support animations and visual effects.
- Allow individual component instances to override their appearance.
- Ensure all style definitions share a single schema.
- Remain framework agnostic.

The design system should serve as the single source of truth for all visual presentation within the CMS.

---

# Decision

A new package named **mcms_design** shall be introduced.

This package is responsible for representing, validating, resolving and compiling the design system.

It shall not contain any rendering logic.

Rendering remains the responsibility of renderer packages.

---

# Architectural Principles

## 1. JSON First

The design system is represented entirely using JSON-compatible domain objects.

CSS is treated as a compilation target rather than the source representation.

This allows the same design system to be consumed by:

- CSS renderers
- HTML renderers
- Visual editors
- Static site generators
- Future rendering targets

---

## 2. Single Style Schema

There shall exist only one Style schema and one StyleValue hierarchy throughout the framework.

The same Style object is used for:

- Component styles
- Component variants
- Theme definitions
- Instance overrides
- Responsive styles
- Interactive states

There shall be no specialised style types.

---

### Style Values

Every design property maps to a StyleValue.

StyleValue represents the design language of the framework.

Style values may represent:

- literal values
- token references
- expressions
- computed values

New value types should be introduced by extending the StyleValue hierarchy rather than modifying the Style model.

---

## 3. Style Composition

Styles are composed through deterministic merging.

Each layer contributes additional information while preserving existing values unless explicitly overridden.

The merge order is:

```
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

---

## 4. Recursive Styles

Styles may contain nested Style objects.

Examples include:

- hover
- focus
- active
- disabled
- responsive breakpoints

This enables recursive merging without introducing additional style types.

---

## 5. Design Tokens

Reusable design values are represented using tokens.

Examples include:

- colors
- spacing
- typography
- shadows
- borders
- radii
- durations
- easing functions

Tokens are referenced throughout the design system rather than duplicating literal values. Tokens are referenced using TokenReference style values and resolved during style resolution.

---

## 6. Semantic Tokens

Semantic tokens represent meaning rather than implementation.

Examples include:

- primary
- secondary
- success
- warning
- surface
- text
- background

Semantic tokens resolve to concrete design tokens.

This allows themes to redefine visual appearance without changing component definitions.

---

## 7. Themes

A Theme represents a complete visual identity.

A theme contains:

- design tokens
- semantic tokens
- component styles
- global styles
- animation definitions

A single theme should completely describe the appearance of an application.

---

## 8. Components Are Presentation Agnostic

Components define structure and behaviour.

Components shall not define colours, typography, spacing or effects.

Visual presentation is delegated entirely to the design system.

---

## 9. Instance Overrides

Individual component instances may override any portion of their resolved style.

Overrides use the same Style schema as every other style definition.

No separate override schema shall exist.

---

## 10. CSS Compilation

The design system compiles into CSS.

Compilation may produce:

- CSS custom properties
- CSS selectors
- media queries
- pseudo selectors
- keyframes
- utility classes

CSS is considered an implementation detail.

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
- Future renderers can reuse the same design model.

### Trade-offs

- The design system requires a style resolution phase before rendering.
- Style merging becomes a core responsibility of the package.
- CSS is generated rather than authored directly.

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
- Multiple rendering backends
