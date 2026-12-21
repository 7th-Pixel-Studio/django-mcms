# ADR-014: MCMS Data Binding and Context Architecture

- **Status:** Accepted; see "Implementation notes" at the end
- **Date:** 2026-08-22
- **Package:** `mcms.data`

## Context

MCMS components need to consume data originating from application models without coupling components directly to Django models or database access.

A component field should continue to receive its expected primitive value. Dynamic data should therefore be represented using a lightweight expression syntax such as:

```text
--post.title--
```

The expression is resolved at runtime against the current data context before the component receives the value.

Data should be introduced into the RenderTree through a dedicated, non-rendering context component. This provides a visible and inspectable boundary in the editor and establishes a data context for all descendant components.

For example:

```text
DataContext
├── Heading
│   └── content = --post.title--
├── Text
│   └── content = --post.summary--
└── Text
    └── content = --post.content--
```

The data source must also be explicitly identified so that its retrieval mechanism is deterministic and extensible. The initial source type is `Internal`, representing application data backed by a registered Django model.

The source definition therefore follows this structure:

```json
{
  "type": "Internal",
  "source": "posts",
  "query": {},
  "context": "post"
}
```

Where:

- `type` identifies the retrieval mechanism.
- `source` identifies the named data source.
- `query` describes retrieval constraints.
- `context` identifies the name under which the resolved data is exposed to descendants.

A source may resolve to either a single object or a collection. These are not treated as separate binding mechanisms. If a source resolves to one object, the descendants render once. If it resolves to a collection, the descendants become an item template and are rendered once for each item.

## Decision

### 1. `mcms.data` will provide data binding and runtime data resolution

`mcms.data` is responsible for resolving declarative data sources and making their results available to components through runtime contexts.

It is **not** responsible for:

- defining Django models;
- database schema creation;
- Django migrations;
- persistence;
- defining MCMS fields;
- rendering components.

Django remains responsible for model persistence and migrations.

`mcms.content` remains responsible for field semantics and MCMS field definitions.

`mcms.render` remains responsible for rendering the RenderTree.

---

### 2. Data contexts are the fundamental binding mechanism

A data context establishes a runtime context for its descendants.

Conceptually:

```text
DataContext
├── source
├── query
├── context
└── children
```

A context component does not produce HTML itself. Its purpose is to establish data availability for its descendants.

The context name is used by data expressions:

```text
--post.title--
--post.author.name--
```

---

### 3. Data expressions use `--...--` syntax

Dynamic values are represented as strings using the MCMS data expression syntax:

```text
--post.title--
```

A normal component field therefore remains a normal value:

```json
{
  "content": "--post.title--"
}
```

No binding object is injected into the field value.

At runtime:

```text
"--post.title--"
        ↓
Expression Resolver
        ↓
Current DataContext
        ↓
post.title
        ↓
"Example Post"
        ↓
Component field
```

The component itself does not need to know that the value originated from a data binding.

The initial implementation should prioritize complete-value expressions such as:

```text
--post.title--
```

Mixed-string interpolation such as:

```text
"Read --post.title-- today"
```

is not required initially and may be introduced later.

---

### 4. Data sources are explicitly typed

A data context must identify the mechanism used to retrieve its data.

The initial source type is:

```text
Internal
```

Example:

```json
{
  "type": "Internal",
  "source": "posts",
  "query": {},
  "context": "post"
}
```

The architecture must allow additional source types in the future without changing the fundamental `DataContext` abstraction.

Potential future source types may include:

```text
Internal
REST
Static
```

but only `Internal` is within the current implementation scope.

---

### 5. `DataRegistry` is a registry of named data sources

`DataRegistry` is retained, but its purpose is now specifically to resolve stable MCMS data source names.

It follows the existing MCMS registry convention:

```python
data_registry.register("posts", Post)
```

The registry therefore provides:

```text
"posts" → Post
```

The registry does **not** own:

- model registration with Django;
- migrations;
- database persistence;
- model construction.

Django remains the authority for those concerns.

---

### 6. Internal sources resolve through registered models

For an `Internal` source:

```json
{
  "type": "Internal",
  "source": "posts",
  "query": {},
  "context": "post"
}
```

the resolution process is:

```text
DataContext
    ↓
type = Internal
    ↓
source = "posts"
    ↓
DataRegistry
    ↓
Post
    ↓
Internal data resolver
    ↓
Post data
```

The registered object is expected to be a Django model or an object that the internal resolver knows how to consume.

---

### 7. Query is part of the data source definition

A data context may specify a query:

```json
{
  "type": "Internal",
  "source": "posts",
  "query": {
    "filter": {
      "published": true
    },
    "order_by": ["-created_at"],
    "limit": 10
  },
  "context": "post"
}
```

The exact query schema is deliberately left open for a subsequent design decision.

The current ADR establishes only that:

```text
source = what data source to use
query  = how to retrieve data from that source
```

The query mechanism must not require components to know about Django's ORM.

---

### 8. Single objects and collections use the same context mechanism

There is no separate collection-binding abstraction.

A source may resolve to:

```text
Post
```

or:

```text
QuerySet[Post]
```

The runtime determines the appropriate behavior from the result.

For a single object:

```text
DataContext
source = post
context = post

    ↓

post → Post

    ↓

render children once
```

For a collection:

```text
DataContext
source = posts
context = post

    ↓

Post #1
Post #2
Post #3

    ↓

render children once per item
```

Thus, the children of a `DataContext` naturally form a **data item template** when the resolved source contains multiple values.

---

### 9. Data contexts may be nested

A child `DataContext` extends the runtime context established by its parent.

For example:

```text
DataContext
source = posts
context = post

├── Heading
│   └── --post.title--
│
└── DataContext
    source = post.author
    context = author

    └── Text
        └── --author.name--
```

The runtime context therefore behaves conceptually as a stack or layered scope:

```text
root context
    ↓
post
    ↓
author
```

This allows descendants to reference both local and ancestor contexts where appropriate.

---

### 10. Components remain data-source agnostic

Components must not directly retrieve application data.

A component should not contain logic such as:

```python
Post.objects.all()
```

or:

```python
Post.objects.get(...)
```

Instead:

```text
DataContext
    ↓
mcms.data
    ↓
resolved runtime context
    ↓
component values
    ↓
mcms.render
```

This keeps components reusable and independent of Django persistence.

---

### 11. `mcms.content` remains responsible for field semantics

The MCMS fields associated with a Django model remain the canonical definitions of MCMS field semantics.

For example:

```python
class Post(models.Model):
    title = models.CharField(max_length=255)
    summary = models.TextField()
    content = models.TextField()

    class MCMS:
        fields = (
            TextField(
                name="title",
                required=True,
            ),
            TextField(
                name="summary",
            ),
            TextField(
                name="content",
                required=True,
            ),
        )
```

`mcms.data` does not translate Django fields into MCMS fields.

When data is resolved, the existing MCMS field definitions may be used for appropriate validation, serialization, deserialization, and other field-level behavior.

---

## Runtime Model

The overall flow is:

```text
Django Model
     │
     │ registered as named data source
     ▼
DataRegistry
     │
     ▼
DataContext
     │
     ├── type
     ├── source
     ├── query
     └── context
     │
     ▼
Data Resolver
     │
     ▼
Runtime Data Context
     │
     ▼
Expression Resolver
     │
     ▼
--post.title--
     │
     ▼
"Example Post"
     │
     ▼
Component
     │
     ▼
mcms.render
```

For collections:

```text
DataContext
     │
     ▼
Post.objects.all()
     │
     ├── Post #1
     ├── Post #2
     └── Post #3
            │
            ▼
      Data Item Context
            │
            ▼
       Child Components
```

The persisted RenderTree remains unchanged. Data contexts and their resolved values are runtime concerns.

---

## Consequences

### Positive

- Components remain independent of Django and database access.
- Component fields continue receiving their expected primitive types.
- Dynamic data is represented with a simple JSON-compatible syntax.
- The editor gets an explicit visual boundary for data contexts.
- Children naturally become item templates for collection results.
- Single-object and collection data use the same abstraction.
- Nested data contexts are possible.
- Source retrieval is predictable because source types are explicit.
- New source types can be added without changing components.
- Django retains full ownership of model persistence and migrations.
- `mcms.content` fields retain their full behavior without reverse translation from Django fields.
- The persisted RenderTree remains declarative and does not need to contain runtime data.

### Negative / Trade-offs

- A data-expression parser is required.
- Runtime context scoping must be defined carefully.
- Query definitions require a separate schema/design.
- Collection results require runtime iteration semantics.
- Security and authorization must be considered when resolving internal data.
- The relationship between data contexts and component rendering needs to be explicitly implemented in `mcms.render`.

## Out of Scope

This ADR does not define:

- the complete query JSON schema;
- REST or external data providers;
- authentication/authorization rules;
- caching;
- pagination;
- filtering syntax beyond establishing the existence of `query`;
- expression functions or transformations;
- mixed-string interpolation;
- mutation of data through bindings;
- editor UI implementation.

These concerns may be addressed in subsequent ADRs.

## Initial Implementation Scope

The first implementation should establish:

1. `DataRegistry` using the existing registry abstraction.
2. `DataContext` definition.
3. `Internal` source resolution.
4. `--expression--` parsing and resolution.
5. Context scoping.
6. Single-object resolution.
7. Collection resolution and child-template iteration.
8. Basic nested contexts.
9. Tests covering the above behavior.

The query schema should be implemented separately once the core context-resolution model is established.

## Implementation notes (0.1.0, 17 December 2026)

Implemented as decided, and since extended:

- source types `Internal`, `Context`, `Json` (a static JSON file) and
  `Search` (site search, M3);
- the query schema (`filter`, `order`, `limit`, `pagination`, `lookup`) with
  a field allow-list per data source;
- mixed text (`By --post.author.name--`), which this record left out, is
  supported; every value is HTML-escaped;
- page path parameters (`--url.slug--`) and query parameters
  (`--query.q--`).

Details: [mcms.data](../../Packages/data.md).
