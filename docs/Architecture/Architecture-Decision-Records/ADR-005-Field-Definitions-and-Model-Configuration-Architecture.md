# ADR-005: Canonical Field Definitions and Model Configuration Architecture

- **Status:** Accepted; see "Implementation notes" at the end
- **Date:** 2026-07-15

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

MCMS SHALL derive field definitions by inspecting Django model fields and combining their relevant properties with optional MCMS-specific configuration declared on the model.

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
             Model Field Inspection
                       |
                       |
              MCMS Configuration
                       |
                       ▼
              Field Normalization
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

from mcms.content.fields import TextField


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

For example, the maximum length of a Django `CharField` SHOULD be inferred from the Django field definition rather than requiring developers to declare it again in the MCMS field configuration.

Where MCMS-specific metadata is absent, MCMS SHOULD use appropriate defaults derived from the Django field definition or the MCMS field type.

### Field definition resolution

MCMS SHALL derive field definitions from Django models by inspecting the model's field definitions and its optional MCMS configuration.

This process SHALL:

- Inspect Django model fields using Django's `_meta` API.
- Identify optional MCMS-specific configuration declared on the model.
- Associate MCMS configuration with its corresponding Django model field.
- Derive supported field properties from Django field metadata.
- Incorporate applicable MCMS-specific metadata.
- Produce normalized MCMS FieldDefinitions.

The field definition resolution process SHALL NOT require Django model fields to be constructed from MCMS fields.

MCMS SHALL NOT introduce a field builder registry or a dedicated Django model field adapter solely for translating MCMS fields into Django model fields.

The resolution process SHALL preserve the separation between Django's persistence responsibilities and MCMS field semantics.

## Consequences

### Advantages

- Maintains Django's native ORM and migration functionality.
- Avoids duplicate definitions of database fields.
- Establishes a clear separation between persistence and CMS-specific field behaviour.
- Provides a consistent MCMS representation of content fields.
- Allows editor widgets and other MCMS functionality to operate independently of Django's internal field implementations.
- Simplifies generation of documentation and schemas.
- Preserves compatibility with conventional Django applications and models.
- Supports future integrations with alternative persistence implementations.
- Allows MCMS-specific metadata to be introduced without modifying Django model definitions.
- Avoids unnecessary adapter and builder abstractions.

### Disadvantages

- Requires MCMS to inspect and interpret Django model fields.
- Some MCMS field properties must be inferred from Django field metadata.
- Additional MCMS-specific configuration may still be necessary for properties that Django cannot provide.
- Field definition resolution must account for differences between Django field types.
- The MCMS representation may not expose every capability of the underlying Django field unless explicitly supported by MCMS.
- Model field resolution must validate MCMS configuration against the actual Django model fields.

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

### MCMS field builders for Django model construction

Rejected.

This approach would introduce a registry of builders responsible for constructing Django model fields from MCMS field definitions.

It would make MCMS responsible for generating persistence structures that are already provided by Django.

Since Django model definitions remain the source of truth for database structure, field builders for constructing Django model fields are unnecessary within this architecture.

### Dedicated field adapter for Django model inspection

Rejected as an initial implementation requirement.

A dedicated adapter would introduce an additional abstraction for inspecting Django model fields and translating them into MCMS field definitions.

Since the model's Django fields and optional MCMS configuration can be inspected directly to derive the normalized MCMS representation, a dedicated field adapter is not required for this process.

Should future integrations introduce a genuine need for independent field translation abstractions, they may be introduced as separate architectural decisions.

## Implementation Notes

The initial implementation will consist of:

- A base `Field` class defining common MCMS field metadata and behaviour.
- Individual MCMS field types such as `TextField`, `BooleanField` and `NumberField`.
- Immutable metadata describing each field.
- A `FieldDefinition` representing the normalized MCMS interpretation of a field.
- A mechanism for reading optional MCMS-specific field configuration from the model's `MCMS` configuration class.
- A field definition resolution process that inspects Django model fields using Django's `_meta` API.
- A mechanism for associating MCMS-specific configuration with Django model fields.

The field definition resolution process SHALL combine inferred Django field metadata with optional MCMS-specific configuration to produce normalized MCMS FieldDefinitions.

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

Field definition resolution SHALL validate MCMS-specific configuration against the Django model fields to which it refers.

The initial implementation SHALL target Django model fields, with additional integrations introduced as the framework evolves.

## Future Considerations

Future integrations may support field definition resolution from:

- Django form fields.
- Django REST Framework serializers.
- JSON Schema.
- OpenAPI specifications.
- GraphQL types.
- Pydantic models.
- Alternative persistence implementations.
- Administrative editor widgets.

Additional integrations may provide their own mechanisms for inspecting and deriving field definitions without requiring changes to the MCMS domain representation.

No changes to the MCMS field semantics should be required when new integrations are introduced.

MCMS will continue to rely on Django's native migration system for Django-backed content models.

Editor-defined content models and dynamic database schema generation are outside the scope of this decision.

## Decision Summary

MCMS FieldDefinitions are the canonical representation of field semantics and capabilities within the MCMS domain.

For Django-backed content models, Django model definitions remain the source of truth for database structure and persistence.

MCMS derives field definitions by inspecting Django model fields and combining their metadata with optional MCMS-specific configuration.

This approach maintains a single, consistent representation of field semantics within MCMS while preserving Django's native ORM and migration functionality.

It establishes a clean separation between the MCMS domain model and the underlying persistence implementation without recreating functionality already provided by Django or introducing unnecessary adapter and builder abstractions.

## Implementation notes (0.1.0, 17 December 2026)

- **Implemented:** the MCMS field types (`mcms.content.fields`), their
  immutable metadata (`FieldDefinition`), validation and editor widgets.
  Components use them for their values. There is no `NumberField`; numbers
  are `IntegerField`, `FloatField` and `DecimalField`.
- **Not implemented yet:** deriving field definitions from Django model
  fields (the `MCMS` configuration class and `_meta` inspection). Data
  sources (ADR-014) use an explicit field allow-list instead.
- **Removed (18 December 2026):** builders that went the other way (an MCMS
  field to a Django model field, `mcms.content.adapters.django`), which this
  ADR argued against, were never used and were removed before 0.1.0.
