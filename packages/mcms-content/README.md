# MCMS Content

`mcms_content` defines MCMS-specific content field semantics for Django models. It provides a canonical MCMS representation of fields while allowing Django to remain the source of truth for database structure and persistence.

## Responsibilities

- Define the canonical MCMS `FieldDefinition` representation.
- Adapt Django model fields into MCMS field definitions through `DjangoModelFieldAdapter`.
- Inspect Django model metadata through `Model._meta`.
- Support MCMS-specific field metadata, such as editor widgets and CMS capabilities.
- Provide a consistent field representation for editor behaviour, validation, serialization, documentation, and other MCMS features.

## Architecture decision

Django model definitions remain authoritative for database schema and persistence. Django migrations continue to manage database changes.

`FieldDefinition` is the canonical representation of field semantics within MCMS; it is not a replacement for Django model fields and does not generate the database schema.

```text
Django Model
    |
    | Model._meta
    v
DjangoModelFieldAdapter
    |
    v
FieldDefinition
    |
    +--> MCMS editor and CMS capabilities
```

### Avoid duplicating Django metadata

The adapter should derive properties already available from Django, rather than requiring developers to declare them again. Examples include:

- Primary-key status
- Nullability and requiredness
- Defaults
- Uniqueness
- Maximum length
- Database indexes and constraints, where applicable

MCMS metadata should describe CMS-specific behaviour, for example:

- Editor widget and widget configuration
- Searchable or sortable capabilities
- CMS-specific validation and behaviour
- Serialization hints
- Documentation metadata

The adapter should use appropriate defaults when optional MCMS metadata is absent.

## Example

The following is illustrative of the intended relationship; use the actual field constructors and metadata API implemented by this package:

```python
from django.db import models


class Article(models.Model):
    title = models.CharField(max_length=255)
    body = models.TextField()

    class MCMS:
        # MCMS-specific field metadata belongs here.
        ...
```

The Django fields continue to define the database columns. The adapter interprets those fields and any supported MCMS metadata to produce `FieldDefinition` objects.

## Architectural integrations

| Package / system | Relationship |
|---|---|
| Django models | Source of truth for database fields and persistence |
| `mcms_core` | Shared domain infrastructure and common exception conventions |

The ADR establishes the adapter and field-definition boundary. Confirm direct imports and declared package dependencies in the implementation.

## Application configuration

This package contains a field_registry which has all Fields registered for use

## Dependencies

### Architectural integrations

Django model metadata is the input to the adapter. MCMS field semantics are the output. The package must not become the owner of Django database schema or migrations.

### Python distribution dependencies

All MCMS Packages rely on django

## Development

```bash
uv run pytest packages/mcms-content/tests
```

Run the repository-configured Ruff and mypy checks where applicable.
