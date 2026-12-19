# ADR-007: Design Language and Style Values

- **Status:** Accepted
- **Date:** 2026-07-15

## Context

The MCMS design system uses a structured, JSON-driven representation of visual presentation.

CSS is the permanent styling language and sole compilation target of the design system.

Style definitions use CSS-compatible property names and values. This allows resolved styles to be translated directly into CSS without requiring a separate abstraction for every CSS property and value.

However, reusable design tokens require a structured representation that supports typing, validation and consistent management.

Representing all design token definitions as untyped strings would limit validation, tooling and editor capabilities.

A dedicated value model is therefore required for design tokens without introducing unnecessary abstractions into the Style model.

---

# Decision

MCMS shall introduce a `StyleValue` hierarchy for representing and validating design token values.

The `StyleValue` hierarchy shall be exclusively responsible for token value representation.

Ordinary Style properties shall accept CSS-compatible literal values or CSS custom property references.

The design language is intentionally CSS-oriented, with CSS as its sole compilation target.

---

# Architectural Principles

## 1. Style Values

Every design token definition shall reference a `StyleValue`.

Style properties do not require `StyleValue` instances.

Instead, Style properties accept:

- Literal CSS-compatible values.
- CSS custom property references using `var(--token-reference)`.

The distinction is illustrated below:

```text
Theme
│
├── Tokens
│   │
│   ├── spacing
│   │   └── medium → StyleValue
│   │
│   └── colors
│       └── primary → StyleValue
│
└── Styles
    │
    ├── padding → "var(--spacing-medium)"
    ├── color   → "var(--colors-primary)"
    └── opacity → "0.8"
```

Styles remain independent of the token value representation. They reference tokens through CSS custom properties.

---

## 2. Typed Design Values

Literal values used in design token definitions shall be represented using strongly typed domain objects.

Examples include:

- ColorValue
- LengthValue
- PercentageValue
- DurationValue
- AngleValue
- NumberValue
- BooleanValue
- StringValue

These types describe the semantic nature of a token value rather than serving as wrappers for ordinary Style property values.

For example:

```json
{
  "tokens": {
    "colors": {
      "primary": {
        "type": "color",
        "value": "#2563EB"
      }
    },
    "spacing": {
      "medium": {
        "type": "length",
        "value": "16px"
      }
    }
  }
}
```

The token value model provides a consistent place for type-specific validation and editor capabilities.

The representation of a token value shall remain independent of how the token is ultimately emitted as a CSS custom property.

---

## 3. Token References

Reusable design values shall be referenced through CSS custom property references.

For example:

```css
var(--colors-primary)
```

Token references within Style definitions do not require separate domain objects.

A token reference does not resolve its value during Style definition or composition.

Resolution and validation of token definitions and references occur during the design system resolution and compilation phases.

The CSS compiler is responsible for generating the corresponding CSS custom property declarations and preserving valid references in generated CSS.

---

## 4. Extensible Design Values

The `StyleValue` hierarchy shall remain open for extension.

New value types should be introduced by implementing additional `StyleValue` types rather than modifying the Style model.

Future examples include:

- ExpressionValue
- FunctionValue
- ComputedValue
- GradientValue
- TransformValue
- FilterValue

New value types shall only be introduced when they represent a meaningful design token concept requiring its own validation or editor behaviour.

CSS-specific syntax and ordinary CSS property values do not require additional `StyleValue` implementations.

---

## 5. Separation of Responsibilities

Each object has a clearly defined responsibility.

- `Style` describes appearance using CSS-compatible properties and values.
- `StyleValue` represents and validates typed design token values.
- `Theme` owns token definitions and style definitions.
- `StyleResolver` resolves style composition, token definitions and token references.
- `CSSCompiler` translates resolved design definitions into CSS.

The `StyleValue` hierarchy shall not become a general-purpose abstraction for all CSS property values.

Style composition and resolution shall operate on the Style schema independently of CSS generation.

---

## Consequences

### Advantages

- Strong validation of design token values.
- Rich editor support for token definitions.
- Consistent representation of reusable design values.
- Simplified Style model without unnecessary value wrappers.
- Direct compatibility between Style definitions and CSS generation.
- Clear separation between token representation and style declarations.
- Reduced complexity in style composition and resolution.
- Consistent integration with semantic tokens and themes.

### Trade-offs

- Additional domain classes are introduced for typed token values.
- Token definitions require validation and resolution before compilation.
- Style property validation must account for CSS-compatible property names and values.
- The design language is intentionally coupled to CSS as its styling language.

---

# Future Work

The following value types are expected to be introduced over time:

- ColorValue
- LengthValue
- PercentageValue
- DurationValue
- AngleValue
- NumberValue
- StringValue
- BooleanValue
- ExpressionValue
- FunctionValue
- ComputedValue
- GradientValue
- TransformValue
- FilterValue