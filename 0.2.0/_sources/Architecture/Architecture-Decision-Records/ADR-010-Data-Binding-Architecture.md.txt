# ADR-010: Declarative Component Data Binding Architecture

> This record is kept for history. Its principles still hold (components do
> not query data; data is resolved before rendering), but the value format
> it describes (`{"type": "binding", "path": …}` values and data providers)
> was replaced by data contexts and `--expression--` values in ADR-014.

- **Status:** Superseded by [ADR-014](ADR-014-Data-Binding-and-Context-Architecture.md) (17 December 2026)
- **Date:** 2026-08-05
- **Decision Owners:** 7th Pixel Studio
- **Scope:** `mcms.components`, future `mcms.data`, `mcms.render`
- **Related Components:** `ComponentDefinition`, `ComponentInstance`, `ComponentValue`, `Binding`, `DataProvider`, `Resolver`

---

## Context

MCMS components are designed to be reusable, composable and editable at runtime.

While some components contain static content, many real-world components require dynamic data.

Examples include:

- Blog cards displaying posts from the database.
- Product cards displaying catalog data.
- User profiles displaying account information.
- Navigation components displaying dynamically configured links.
- Content sections populated from CMS-managed content.

A component should not need to know where its data originates.

A blog card should not directly query a blog model.

A product card should not directly depend on a commerce package.

A component should instead declare what data it requires and allow the runtime system to resolve that data.

---

## Decision

MCMS adopts a **declarative data binding architecture**.

Components may receive values through three distinct mechanisms:

1. Literal Values
2. Bindings
3. Data Providers

Components declare their data requirements but do not retrieve data directly.

Data resolution occurs before rendering.

---

# Value Resolution Model

Component values follow the model:

```text
Component Value

        │

        ├── Literal Value

        │

        └── Binding Value
```

A value may either contain a static value or reference dynamically resolved data.

---

# Literal Values

Literal values represent static component data.

Example:

```json
{
  "type": "literal",
  "value": "Welcome to MCMS"
}
```

Literal values are resolved without external data sources.

Examples:

- Button labels
- Static headings
- Default descriptions
- Fixed configuration values

---

# Binding Values

Bindings represent declarative references to external data.

Example:

```json
{
  "type": "binding",
  "path": "item.title"
}
```

Bindings do not contain executable logic.

They are references that are resolved against a provided data context.

Examples:

```text
page.title

item.image

author.name

site.name
```

Bindings intentionally avoid embedding template syntax such as:

```django
{{ blog.title }}
```

because component definitions should remain independent of any rendering engine or template language.

---

# Data Providers

Data Providers supply the context used by bindings.

A component does not query data sources directly.

Instead:

```text
Component

↓

Requests Data Context

↓

Provider

↓

Resolved Data
```

Examples of providers:

- Current Page
- Current User
- Recent Posts
- Featured Products
- Search Results
- Site Configuration

Providers may retrieve data from:

- Database models
- External APIs
- Static files
- Third-party integrations

The component remains unaware of the underlying source.

---

# Collection Resolution

The binding system supports dynamic collections.

Components may declare that they operate over a collection of data.

Example:

```text
Blog Grid

Data Provider:

Recent Posts

Child Component:

Blog Card
```

During resolution:

```text
Blog Grid

↓

Recent Posts

↓

Post 1
Post 2
Post 3

↓

Blog Card
Blog Card
Blog Card
```

Collections allow components to support:

- Lists
- Galleries
- Search results
- Product grids
- Related content

without embedding iteration logic inside components.

---

# Resolution Pipeline

Dynamic data resolution occurs before rendering.

The complete pipeline becomes:

```text
Component Definition

        │

        ▼

Component Instance

        │

        ▼

Data Provider Resolution

        │

        ▼

Binding Resolution

        │

        ▼

Resolved Component Tree

        │

        ▼

Render Tree

        │

        ▼

Renderer

        │

        ▼

HTML
```

The renderer receives fully resolved data and does not perform data lookup.

---

# Separation of Responsibilities

## `mcms.components`

Responsible for:

- defining component schemas
- defining component composition
- declaring component values
- declaring bindings

It does not retrieve external data.

---

## Future `mcms.data`

Responsible for:

- data providers
- binding resolution
- data contexts
- value transformations
- external integrations

---

## `mcms.render`

Responsible for:

- converting resolved component structures into render nodes
- producing final output

It does not resolve data.

---

# Component Model Implications

Components should not store values only as raw primitives.

Instead, component values should be represented through an abstraction that allows future extension.

Conceptually:

```text
ComponentValue

    ├── LiteralValue

    └── BindingValue
```

This allows future support for:

- dynamic content
- personalization
- conditional values
- computed values
- external data sources

without changing the component architecture.

---

# Runtime Component Editing

This architecture enables visual editing tools to expose data connections without requiring users to write template expressions.

For example:

Instead of:

```text
{{ blog.title }}
```

The editor may represent:

```text
Current Blog Post

↓

Title
```

Internally storing:

```json
{
  "provider": "current_post",
  "path": "title"
}
```

This keeps component definitions structured, inspectable and editable.

---

# Alternatives Considered

## Embedded Template Expressions

Example:

```django
{{ blog.title }}
```

Rejected because:

- Couples components to Django templates.
- Introduces a template language dependency.
- Makes validation difficult.
- Makes visual editing harder.
- Allows component definitions to contain executable-like expressions.

---

## Components Querying Data Directly

Example:

```python
class BlogCard:
    posts = Blog.objects.all()
```

Rejected because:

- Creates tight coupling between components and data sources.
- Prevents component reuse across applications.
- Makes testing harder.
- Prevents external data sources.
- Violates separation between presentation and data.

---

## Passing Arbitrary Context Dictionaries

Example:

```python
render(component, context)
```

Rejected because:

- Provides no schema.
- Makes dependencies implicit.
- Reduces editor capabilities.
- Makes serialization difficult.

---

# Consequences

## Positive

- Components remain reusable and data-source independent.
- Runtime component editing becomes possible.
- Dynamic content is supported without templates.
- External integrations become possible.
- Components can be serialized and inspected.
- Visual editors can understand component data requirements.
- Rendering remains separated from data resolution.

## Trade-offs

- Requires an additional resolution phase.
- Requires a future data provider architecture.
- Component definitions become more structured than simple templates.
- Binding validation becomes an additional concern.

---

# Architectural Principles

This decision establishes the following principles:

- Components declare data requirements; they do not retrieve data.
- Data resolution occurs before rendering.
- Values may be static or dynamically resolved.
- Bindings are declarative references, not executable expressions.
- Data providers abstract the source of information.
- Components remain independent of storage and backend systems.
- Rendering operates only on resolved component structures.
