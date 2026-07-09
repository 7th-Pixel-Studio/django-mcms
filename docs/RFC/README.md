# RFC Process

**Project:** django-mcms

**Documentation Version:** 0.1.0

**Status:** Draft

**Applies To:** Entire Project

**Author:** 7th Pixel Studio

---

# Purpose

This document defines the Request for Comments (RFC) process used by **django-mcms**.

RFCs provide a structured method for proposing, discussing, approving, and documenting significant architectural and design decisions.

RFCs exist to preserve the reasoning behind major changes to the framework and provide a historical record of how the architecture has evolved.

---

# Scope

The RFC process applies to proposals that significantly affect the framework, including but not limited to:

- Architecture
- Public APIs
- Package boundaries
- Rendering behaviour
- Component system
- Design System
- Registry architecture
- Testing philosophy
- Versioning
- Extension mechanisms

Minor bug fixes, documentation improvements, implementation details, and internal refactoring do not normally require an RFC.

---

# Goals

The RFC process shall:

- Encourage thoughtful architectural discussion.
- Document the motivation behind significant decisions.
- Record alternative solutions that were considered.
- Preserve architectural history.
- Reduce undocumented breaking changes.
- Improve long-term maintainability.

---

# Non-Goals

RFCs are not intended to:

- Track implementation progress.
- Replace issue tracking.
- Document bugs.
- Serve as user documentation.
- Describe every implementation detail.

---

# When an RFC is Required

An RFC shall be created when a proposal introduces one or more of the following:

- A new package.
- A new architectural layer.
- A change to package responsibilities.
- A new public API.
- A breaking API change.
- A new extension point.
- A new registry.
- A change to the Design System specification.
- A change to the rendering pipeline.
- A significant change to the testing philosophy.
- A major change to coding standards.

Contributors may create RFCs for any proposal they believe would benefit from architectural discussion.

---

# RFC Lifecycle

Every RFC shall progress through the following lifecycle.

```text
Draft

↓

Discussion

↓

Accepted

↓

Implemented

↓

Archived
```

An RFC may alternatively become:

```text
Rejected
```

or

```text
Superseded
```

if replaced by a newer proposal.

RFCs remain part of the project history regardless of outcome.

---

# RFC Status

Each RFC shall declare one of the following statuses.

## Draft

The proposal is under active development.

---

## Discussion

The proposal is open for community feedback.

---

## Accepted

The proposal has been approved.

Implementation may begin.

---

## Implemented

The proposal has been implemented.

The RFC now represents historical context.

---

## Rejected

The proposal has been declined.

Rejected RFCs remain in the repository for historical purposes.

---

## Superseded

The proposal has been replaced by another accepted RFC.

The superseding RFC shall be referenced.

---

## Archived

The RFC is retained for historical reference and no longer represents current architecture.

---

# RFC Numbering

RFCs shall be numbered sequentially.

Examples:

```text
RFC-0001

RFC-0002

RFC-0003
```

Numbers shall never be reused.

---

# RFC Naming

RFC filenames shall follow the format:

```text
RFC-XXXX-Short-Descriptive-Title.md
```

Example:

```text
RFC-0001-Open-Framework-Private-Tooling.md
```

---

# RFC Structure

Each RFC shall contain the following sections.

- Title
- Metadata
- Summary
- Motivation
- Goals
- Non-Goals
- Proposal
- Alternatives Considered
- Compatibility
- Risks
- Future Considerations
- References

Additional sections may be included where appropriate.

---

# Approval

An RFC shall not be considered authoritative until its status becomes **Accepted**.

Implementation should not begin before architectural approval except for prototypes or experimental work.

---

# Relationship to the Architecture

Architecture documents describe the current state of the framework.

RFCs describe how and why architectural decisions were made.

Once an RFC has been accepted and implemented, the relevant Architecture documents shall be updated to reflect the new design.

Architecture documentation is therefore considered the primary source of truth.

RFCs provide supporting historical context.

---

# Versioning

Accepted RFCs may not be modified in a way that changes their intent.

Corrections for grammar, formatting, or factual errors are permitted.

If an accepted architectural decision changes, a new RFC shall be created.

---

# Future Evolution

The RFC process may itself evolve.

Changes to the RFC process shall require a new RFC.

---

# Summary

RFCs provide a structured decision-making process for django-mcms.

They exist to document significant architectural proposals, preserve design history, and guide the long-term evolution of the framework.

Accepted RFCs influence the architecture.

Architecture documents define the framework.
