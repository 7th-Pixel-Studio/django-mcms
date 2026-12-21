# ADR-013: MCMS Files Architecture

- **Status:** Accepted; amended 2026-12-21 (see "Amendment 1" below, which takes precedence)
- **Date:** 2026-08-21
- **Scope:** `mcms.files`

## Amendment 1 (2026-12-21, M12a): folders, image details and renditions

Three items of "Future Considerations" below are now part of `mcms.files`:

1. **Folders** are paths stored on each file (`folder`, such as
   `blog/2026`), not a table of their own: a folder exists while a file is
   in it, and moving files is one update. Folders organise the library
   only; storage keys and URLs do not change.
2. **Image details** are stored on the file: `alt_text`, a focal point
   (`focal_x`, `focal_y` in percent) and, when known, `width` and
   `height`.
3. **Renditions** (smaller WebP copies, never crops) are made by
   `FileManager.create` when Pillow is installed, stored through the same
   `FileStorage` under `renditions/<file id>/`, recorded in
   `File.metadata["renditions"]` and deleted with their file. Pillow is an
   optional extra (`django-mcms[images]`): without it nothing else changes.

Pages find the file behind an image's URL through
`FileStorage.key_for_url` and `FileManager.image_for_url`; the renderer
receives that lookup (`Renderer(image_lookup=…)`) and depends on no
storage. Per-screen crops ("art direction") remain out of scope.

## Context

MCMS requires a system for managing files and other media assets used by
pages, components, templates, and other parts of the CMS.

The file system needs to address two separate concerns:

1. Representing a file as an MCMS domain object.
2. Storing and retrieving the actual file bytes.

The persistence mechanism must also be independent from the physical storage
backend. A file may eventually be stored on the local filesystem, Amazon S3,
or another storage provider without changing the domain representation or
database structure.

The architecture should also remain consistent with the boundaries established
by the other MCMS packages:

- Domain objects should not depend on Django.
- Django models should be persistence representations of domain objects.
- Repositories should own persistence operations.
- Infrastructure implementations should be replaceable.
- Unnecessary application/service abstractions should be avoided.

## Decision

`mcms.files` will use a layered architecture consisting of:

- `File` — domain object representing a managed file.
- `FileStorage` — abstract class defining the physical storage contract.
- `LocalFileStorage` — local filesystem implementation of `FileStorage`.
- `FileModel` — Django persistence model.
- `FileRepository` — persistence boundary between the domain and Django.
- `FileManager` — coordinates operations that span both persistence and
  physical storage.

### 1. File is a domain object

`File` represents the CMS-level identity and metadata of a file.

It contains information such as:

- ID
- name
- MIME type
- size
- storage key
- status
- metadata
- creation timestamp
- modification timestamp

The `File` domain object has no dependency on Django or a specific storage
backend.

The actual file contents are not part of the domain object.

### 2. Physical storage is separated from persistence

The actual bytes of a file are managed by `FileStorage`.

The relationship is:

    File
      |
      | storage_key
      v
    FileStorage
      |
      +-- LocalFileStorage
      +-- future storage implementations

`FileStorage` is an abstract base class using Python's `ABC` mechanism.

All storage operations are abstract and must be implemented by concrete
subclasses.

The storage contract currently consists of:

- `save()`
- `delete()`
- `exists()`
- `open()`
- `url()`

### 3. Storage keys identify physical files

`File.storage_key` identifies the physical location of the file within the
configured storage backend.

The database therefore does not store the file contents.

Instead:

    FileModel
        |
        +-- metadata
        +-- storage_key
                     |
                     v
               FileStorage
                     |
                     v
                file bytes

This allows the storage backend to change without changing the domain model.

### 4. Local storage is the initial implementation

`LocalFileStorage` is the initial concrete implementation of `FileStorage`.

It stores files beneath a configured root directory and exposes them through
a configured base URL.

Storage keys are resolved relative to the storage root.

The implementation must prevent a storage key from escaping the configured
root directory through path traversal.

For example:

    images/hero.jpg

is valid, while:

    ../outside.txt

must be rejected.

### 5. Django persistence is separate from the domain

`FileModel` is the Django persistence representation of `File`.

It stores:

- ID
- name
- MIME type
- size
- storage key
- status
- metadata
- created timestamp
- updated timestamp

`FileModel` does not use Django's `FileField` for the physical file.

The physical file remains the responsibility of `FileStorage`.

### 6. FileRepository owns persistence

`FileRepository` provides persistence operations for `File`.

It is responsible for translating between:

    File <-> FileModel

The repository provides operations such as:

- `create()`
- `get()`
- `save()`
- `delete()`

`FileRepository` does not manipulate physical file contents.

It should not depend on `FileStorage`.

### 7. FileManager coordinates cross-boundary operations

Some file operations involve both the database and physical storage.

For example, creating a file requires:

    FileStorage.save()
             +
    FileRepository.create()

These operations cannot be made truly atomic because database transactions
cannot atomically include arbitrary filesystem or external object-storage
operations.

`FileManager` therefore coordinates these operations.

For creation, the physical file is stored first and the database record is
then persisted. If persistence fails, the manager attempts to remove the
physical file as compensation.

The manager is not the domain owner of `File`; it is an application-level
coordinator.

### 8. File lifecycle distinguishes archiving from purging

Files have an explicit lifecycle status.

Currently:

- `ACTIVE`
- `ARCHIVED`

Archiving removes a file from active CMS use without immediately removing its
physical contents.

Physical deletion is represented by a separate purge operation.

Conceptually:

    ACTIVE
      |
      v
    ARCHIVED
      |
      v
    PURGED

This distinction allows future cleanup mechanisms to safely remove archived
files without immediately destroying the persistence record.

### 9. No FileRegistry

`mcms.files` does not introduce an in-memory `FileRegistry`.

Files are persisted through the repository and loaded when required.

Caching may be introduced later if profiling demonstrates a need for it, but
caching is not part of the current architecture.

### 10. No generic service layer

`FileManager` exists specifically because file operations cross two distinct
infrastructure boundaries:

    Database
    Physical storage

A generic `FileService` abstraction is not introduced merely for the sake of
having a service layer.

Additional abstractions should only be introduced when a concrete
responsibility requires them.

## Consequences

### Positive consequences

- The domain remains independent of Django.
- The database is independent of the physical storage backend.
- Local filesystem storage can later be replaced with S3 or another backend.
- File metadata can be queried without accessing the physical file.
- Storage operations can be tested independently from Django.
- Persistence can be tested independently from storage.
- Cross-boundary operations have an explicit coordinator.
- Archiving provides a safer lifecycle than immediate physical deletion.
- The architecture remains consistent with the separation used by other MCMS
  packages.

### Negative consequences

- Creating or deleting a file involves multiple systems.
- Database transactions cannot provide complete atomicity across the database
  and physical storage.
- Failed storage/database operations may require compensating actions.
- A future cleanup mechanism may be required for orphaned physical files.
- There is additional code compared with simply using Django's `FileField`.

## Rejected Alternatives

### Django FileField

Rejected because it couples the persistence model directly to Django's file
storage mechanism and makes the storage boundary less explicit.

### Protocol-based FileStorage

Rejected in favor of an abstract base class because the project requires an
explicit storage contract where concrete implementations must implement every
storage operation.

### FileRepository managing physical storage

Rejected because repositories are responsible for persistence, not physical
file management.

### File containing a FileStorage instance

Rejected because the domain object should not depend on infrastructure.

### Immediate physical deletion on archive

Rejected because archiving should preserve the physical asset and allow future
cleanup or restoration workflows.

### FileRegistry

Rejected because an in-memory registry provides no demonstrated benefit at
this stage. Caching can be introduced later if required.

### Generic FileService

Rejected because it would add an abstraction without a specific responsibility.
`FileManager` is retained because it coordinates operations spanning database
persistence and physical storage.

## Future Considerations

The following are intentionally outside the current implementation:

- S3 or other object-storage implementations.
- Background cleanup of archived files.
- Orphan-file detection.
- File deduplication.
- File versioning.
- Folder/directory management.
- Image transformations and thumbnails.
- Upload sessions or chunked uploads.
- File access permissions.
- CDN integration.
- Storage quotas.
