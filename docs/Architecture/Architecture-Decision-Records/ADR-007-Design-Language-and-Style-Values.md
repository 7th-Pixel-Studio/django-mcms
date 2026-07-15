# ADR: Design Language and Style Values

- **Status:** Accepted
- **Date:** 2026-07-15

## Context

The design system is intended to be platform-agnostic and must not model CSS directly.

Although CSS is the primary rendering target, future renderers may generate alternative outputs such as PDFs, emails, mobile styles, or visual editor previews.

Representing design values as CSS strings (e.g. `"16px"` or `"#2563EB"`) tightly couples the design system to CSS syntax and limits validation, tooling and future extensibility.

A richer domain model is required.

---

# Decision

MCMS shall define its own design language.

The design language consists of strongly typed design values represented by the `StyleValue` hierarchy.

Every style property maps to a `StyleValue`.

The design language is independent of CSS.

---

# Architectural Principles

## 1. Style Values

Every property within a `Style` references a `StyleValue`.

```text
Style
│
└── properties
      │
      ├── background → StyleValue
      ├── padding    → StyleValue
      ├── color      → StyleValue
      └── ...
```

Styles do not contain raw CSS values.

---

## 2. Typed Design Values

Literal values shall be represented using strongly typed domain objects.

Examples include:

- ColorValue
- LengthValue
- PercentageValue
- DurationValue
- AngleValue
- NumberValue
- BooleanValue
- StringValue

These types describe design concepts rather than CSS syntax.

---

## 3. Token References

Reusable design values shall be referenced through `TokenReference`.

A `TokenReference` does not resolve its value.

Resolution occurs during the style resolution phase.

---

## 4. Extensible Design Language

The design language shall be open for extension.

New design concepts should be introduced by implementing additional `StyleValue` types rather than modifying the `Style` model.

Future examples include:

- ExpressionValue
- FunctionValue
- ComputedValue
- VariableReference

---

## 5. Separation of Responsibilities

Each object has a single responsibility.

- `Style` describes appearance.
- `StyleValue` represents a design value.
- `TokenReference` references a token.
- `Theme` owns token definitions.
- `StyleResolver` resolves references.
- `CSSCompiler` translates resolved styles into CSS.

---

## Consequences

### Advantages

- Strong compile-time validation.
- Rich editor support.
- Platform-independent design model.
- Easier introduction of future renderers.
- Elimination of CSS parsing within the domain model.
- Clear separation between design representation and rendering.

### Trade-offs

- Additional domain classes are introduced.
- Style values require a resolution phase before compilation.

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
