# ADR-0005: Canonical Field Definitions and Adapter Architecture

## Status

Accepted

## Context

One of the primary goals of **django-mcms** is to provide a reusable, modular content management framework whose domain model is independent of Django's implementation details.

While Django provides excellent abstractions for models, forms, serializers and administration, these abstractions are specific to Django. If MCMS field definitions were implemented as subclasses or wrappers of Django fields, the framework would become tightly coupled to Django and duplicate configuration across multiple layers.

For example, a simple text field would require defining similar information for:

- Database model fields
- Form fields
- API serializers
- JSON schema
- Editor widgets
- Validation rules

Maintaining multiple definitions for the same field increases complexity and introduces the risk of inconsistent behaviour.

## Decision

MCMS field types SHALL be the canonical definition of every field within the framework.

Each field type represents the semantic meaning and capabilities of a field rather than any specific implementation.

For example:

- Text Field
- Rich Text Field
- Boolean Field
- Number Field
- Date Field
- Image Field

A field definition contains metadata describing its capabilities, constraints and behaviour.

Examples include:

- Value type
- Default value
- Required status
- Validation rules
- Searchability
- Sortability
- Widget hints
- Serialization hints
- Documentation metadata

MCMS field definitions SHALL NOT directly create Django model fields, Django form fields or other framework-specific objects.

Instead, framework-specific implementations SHALL be generated through adapters.

```
                 MCMS Field Definition
                        │
        ┌───────────────┼───────────────┐
        │               │               │
        ▼               ▼               ▼
  Model Adapter   Form Adapter   Schema Adapter
        │               │               │
        ▼               ▼               ▼
 Django Models   Django Forms    JSON Schema
```

Each adapter is responsible for translating the field metadata into the appropriate representation for its target system.

## Consequences

### Advantages

- Single source of truth for all field definitions.
- Elimination of duplicated configuration across models, forms and serializers.
- Framework-agnostic field definitions.
- Simplified generation of documentation and schemas.
- Easier support for future adapters such as:
  - OpenAPI
  - GraphQL
  - Pydantic
  - Alternate storage backends

- Improved extensibility for third-party packages.

### Disadvantages

- Slightly more abstraction than directly using Django fields.
- Additional adapter layer must be maintained.
- Initial implementation requires more design effort.

## Alternatives Considered

### Wrap Django model fields

Rejected.

This would tightly couple MCMS to Django's ORM and make it difficult to generate forms, schemas and other representations without duplicating logic.

### Subclass Django model fields

Rejected.

Although this provides reuse of Django's implementation, it still makes Django the source of truth instead of MCMS.

### Independent definitions with duplicated adapters

Rejected.

Maintaining separate definitions for models, forms and serializers would violate the DRY principle and increase maintenance costs.

## Implementation Notes

The initial implementation will consist of:

- A base `Field` class defining common metadata and behaviour.
- Individual field types such as `TextField`, `BooleanField` and `NumberField`.
- Immutable metadata describing each field.
- Adapter interfaces responsible for translating field definitions into framework-specific implementations.

Adapters will initially target Django model fields and Django form fields, with additional adapters introduced as the framework evolves.

## Future Considerations

Future adapters may generate:

- Django model fields
- Django form fields
- Django REST Framework serializers
- JSON Schema
- OpenAPI specifications
- GraphQL types
- Pydantic models
- Administrative editor widgets

No changes to field definitions should be required when new adapters are introduced.

## Decision Summary

MCMS field definitions are the canonical representation of content fields.

All framework-specific implementations SHALL be generated from these definitions through adapters, ensuring a single source of truth and maintaining a clean separation between the MCMS domain model and the underlying framework.
