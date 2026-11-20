# ADR-0005: Canonical Field Definitions and Adapter Architecture

**Status:** Accepted

## Context

One of the primary goals of **django-mcms** is to provide a reusable, modular content management framework whose domain model is independent of Django's implementation details.

While Django provides excellent abstractions for models, forms, serializers and administration, these abstractions are specific to Django. MCMS requires its own representation of content fields to support functionality such as editor widgets, validation, serialization, searchability and documentation without directly coupling these capabilities to Django's implementation.

However, Django also provides an established ORM and database migration system. Replacing its model definitions with independently declared MCMS fields would introduce unnecessary complexity, particularly around model discovery, schema generation and migration management.

For example, a simple text field has properties that belong to different concerns:

- Database storage type and constraints.
- Default database value.
- Field validation.
- Editor widget configuration.
- Searchability and sortability.
- Serialization and documentation metadata.

Some of these properties can be inferred directly from Django model fields, while others are specific to MCMS.

Maintaining entirely separate definitions for these properties would introduce duplication and the risk of inconsistent behaviour. Conversely, making MCMS responsible for generating Django models would duplicate functionality already provided by Django and complicate the use of its native migration system.

MCMS therefore requires an architecture that combines Django's persistence definitions with MCMS-specific field semantics while maintaining a clear separation of responsibilities.

## Decision

MCMS FieldDefinitions SHALL be the canonical representation of field semantics and capabilities within the MCMS domain.

Persistence-specific properties and database constraints SHALL remain the responsibility of the underlying persistence implementation.

For Django-backed content models, Django model definitions SHALL remain the source of truth for database structure and persistence.

MCMS adapters SHALL inspect Django model fields and translate their relevant properties into MCMS FieldDefinitions, enriching them with optional MCMS-specific metadata where necessary.

This establishes two distinct responsibilities:

1. **Django Models:** Define the database structure, persistence behaviour and database-level constraints.
2. **MCMS FieldDefinitions:** Define how fields are understood, interpreted and used within the MCMS domain.

For example, a Django `CharField` can provide information about its storage type, maximum length, default value and database constraints. The corresponding MCMS FieldDefinition can additionally describe its editor widget, searchability, sortability and other CMS-specific capabilities.

The relationship is illustrated below:

```text
                  Django Model
                       |
                       |
                       ▼
             Django Model Adapter
                       |
                       ▼
                MCMS FieldDefinition
                       |
          ┌────────────┼────────────┐
          │            │            │
          ▼            ▼            ▼
      Editor       Validation   Serialization
      Widgets                     and Schemas
          │            │            │
          └────────────┼────────────┘
                       │
                       ▼
              Other MCMS Features
```

MCMS FieldDefinitions SHALL NOT directly create Django model fields or manage database schema changes.

Django's native model definition, application discovery and migration mechanisms SHALL remain responsible for database schema management.

### MCMS-specific model configuration

Developers MAY provide additional MCMS-specific field metadata through an `MCMS` configuration class on their Django models.

For example:

```python
import uuid

from django.db import models

from mcms_content.fields import TextField


class Destination(models.Model):
    """Represents a travel destination."""

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
    )

    title = models.CharField(max_length=255)

    image = models.TextField(
        default="/static/mcms/demo/amboseli.jpg",
    )

    summary = models.TextField()

    def __str__(self) -> str:
        return self.title

    class MCMS:
        """MCMS-specific content configuration."""

        title = TextField(
            name="title",
            widget="text",
            searchable=True,
            sortable=True,
        )

        image = TextField(
            name="image",
            widget="image",
        )
```

The Django model remains responsible for persistence-related properties. The MCMS configuration provides additional metadata that cannot be inferred from Django's model definition.

Properties already available through Django's `_meta` API SHOULD NOT be unnecessarily duplicated in MCMS configuration.

For example, the adapter SHOULD infer the maximum length of a Django `CharField` rather than requiring developers to declare it again in the MCMS field configuration.

Where MCMS-specific metadata is absent, the adapter SHOULD use appropriate defaults derived from the Django field definition or the MCMS field type.

## Consequences

### Advantages

- Maintains Django's native ORM and migration functionality.
- Avoids duplicate definitions of database fields.
- Establishes a clear separation between persistence and CMS-specific field behaviour.
- Provides a consistent MCMS representation of content fields.
- Allows editor widgets and other MCMS functionality to operate independently of Django's internal field implementations.
- Simplifies generation of documentation and schemas.
- Preserves compatibility with conventional Django applications and models.
- Supports future adapters for other persistence implementations.
- Allows MCMS-specific metadata to be introduced without modifying Django model definitions.

### Disadvantages

- Requires adapters to inspect and interpret Django model fields.
- Some MCMS field properties must be inferred from Django field metadata.
- Additional MCMS-specific configuration may still be necessary for properties that Django cannot provide.
- Adapter implementations must account for differences between Django field types.
- The MCMS representation may not expose every capability of the underlying Django field unless explicitly supported by an adapter.

## Alternatives Considered

### MCMS fields as the primary model definitions

Rejected.

This approach would make MCMS field definitions responsible for generating Django model fields and potentially entire Django models.

Although this preserves MCMS as the primary source of field definitions, it introduces complexity around Django model construction, application registration, migration discovery and historical migration states.

It would also require additional infrastructure to maintain compatibility with Django's native migration system.

Since MCMS intends to use Django's ORM and migration functionality, this additional complexity is unnecessary.

### Wrap Django model fields

Rejected.

Making MCMS fields direct wrappers around Django model fields would tightly couple the MCMS domain model to Django's ORM.

It would also make it difficult to support other persistence implementations without introducing additional abstractions.

### Subclass Django model fields

Rejected.

Although this would provide access to Django's field implementation, it would make Django the foundation of MCMS field definitions rather than keeping the MCMS domain representation independent.

It would also unnecessarily couple editor and other CMS-specific functionality to Django's ORM.

### Independent definitions with duplicated adapters

Rejected.

Maintaining separate definitions for Django models, forms, serializers and other representations would violate the DRY principle and increase maintenance costs.

The same field properties could become inconsistent across different implementations.

## Implementation Notes

The initial implementation will consist of:

- A base `Field` class defining common MCMS field metadata and behaviour.
- Individual MCMS field types such as `TextField`, `BooleanField` and `NumberField`.
- Immutable metadata describing each field.
- A `FieldDefinition` representing the normalized MCMS interpretation of a field.
- A `DjangoModelFieldAdapter` responsible for inspecting Django model fields and producing corresponding MCMS FieldDefinitions.
- A mechanism for reading optional MCMS-specific field configuration from the model's `MCMS` configuration class.
- A registry of model adapters to allow additional persistence implementations to be introduced.

The Django model adapter SHALL use Django's `_meta` API to inspect model fields and derive relevant field properties.

The adapter SHALL combine inferred Django field metadata with optional MCMS-specific configuration to produce normalized MCMS FieldDefinitions.

MCMS-specific metadata SHOULD take precedence only for properties that are explicitly intended to be configurable within MCMS. It SHALL NOT override database-level constraints or persistence behaviour defined by Django.

Django model fields SHALL remain responsible for:

- Database column types.
- Database defaults.
- Primary keys.
- Database nullability.
- Database uniqueness constraints.
- Database indexes and other persistence constraints.

MCMS FieldDefinitions SHALL be responsible for:

- Editor widget selection and configuration.
- Searchability and sortability.
- CMS-specific validation and behaviour.
- Serialization hints.
- Documentation metadata.
- Other field capabilities required by MCMS.

Adapters will initially target Django model fields, with additional adapters introduced as the framework evolves.

## Future Considerations

Future adapters may support:

- Django form fields.
- Django REST Framework serializers.
- JSON Schema.
- OpenAPI specifications.
- GraphQL types.
- Pydantic models.
- Alternative persistence implementations.
- Administrative editor widgets.

Additional persistence adapters may provide their own mechanisms for inspecting and translating field definitions without requiring changes to the MCMS domain representation.

No changes to the MCMS field semantics should be required when new adapters are introduced.

MCMS will continue to rely on Django's native migration system for Django-backed content models.

Editor-defined content models and dynamic database schema generation are outside the scope of this decision.

## Decision Summary

MCMS FieldDefinitions are the canonical representation of field semantics and capabilities within the MCMS domain.

For Django-backed content models, Django model definitions remain the source of truth for database structure and persistence.

Adapters inspect Django model fields and combine their metadata with optional MCMS-specific configuration to produce normalized MCMS FieldDefinitions.

This approach maintains a single, consistent representation of field semantics within MCMS while preserving Django's native ORM and migration functionality.

It establishes a clean separation between the MCMS domain model and the underlying persistence implementation without recreating functionality already provided by Django.