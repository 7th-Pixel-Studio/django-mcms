# ADR-016: Single Distribution with Sub-packages

**Status:** Accepted (16 December 2026)

**Supersedes:** [ADR-001](ADR-001-Monorepo-Architecture.md), [ADR-002](ADR-002-Package-Structure.md)

**Amends:** [ADR-003](ADR-003-uv-Workspace.md)

## Context

Until milestone M0, django-mcms was a uv workspace of 12 separately published
packages (`mcms-core`, `mcms-render`, …) plus a demo application (`apps/mcms`).
In practice:

- A website needs nearly all of the packages, so users installed 12 distributions
  and had to keep their versions in step.
- Publishing to public PyPI would have needed 12 project names and 12 releases for
  every change.
- Packages had undeclared dependencies on each other and on the demo application,
  so independent installation did not actually work.
- Package tests ran under the demo application's settings.

## Decision

django-mcms is published as **one distribution, `django-mcms`**, containing one
import package, `mcms`, with a sub-package for each capability:

```text
src/mcms/
  core/  content/  design/  components/  data/  render/
  templates/  layouts/  pages/  files/  plugins/  editor/
```

1. **Each sub-package is a Django app.** Its `AppConfig.name` is the dotted path
   (`mcms.pages`) and its `label` keeps the historical name (`mcms_pages`), so
   database tables, migrations and `apps.get_app_config()` lookups are stable.
2. **Layering is kept in code.** The layers in the Package Architecture document
   still apply: a sub-package imports only from its own layer or lower ones.
3. **One version.** All sub-packages share the distribution's version number.
4. **Tests live outside the package**, in `tests/<sub-package>/`, and run under
   `tests/settings.py` with no demo code installed.
5. **The demo is a separate application**, `mcms-demo/`, in the same uv workspace.
   It depends on `django-mcms` and is never published.
6. **The top-level `mcms` package** becomes the runtime (milestone M1): the
   object that wires the sub-packages together and serves pages.

## Repository layout

```text
django-mcms/
  src/mcms/          the distribution's code
  tests/             unit and integration tests, one folder per sub-package
  mcms-demo/         demo application (uv workspace member, unpublished)
  docs/              architecture, design records, sub-package pages, guides
  scripts/           check.py and other development scripts
  .github/workflows/ CI and release automation
  DEVELOPMENT.md     how to work on the project, and the milestone tracker
```

## Rationale

- One `pip install django-mcms` gives a working CMS.
- One version and one changelog make upgrades predictable.
- Sub-packages stay separate Django apps, so the architecture's separation of
  concerns is unchanged.

## Consequences

### Positive

- Simpler installation, releases and dependency management.
- Cross-sub-package changes ship together and are tested together.
- Tests no longer depend on the demo application.

### Negative

- A project cannot install one capability alone; it installs the distribution and
  enables the apps it needs.
- Import paths changed from `mcms_pages` to `mcms.pages`. Before the first public
  release this affects no external users.

## Alternatives considered

### Keep 12 distributions plus a meta-package

Rejected: it keeps 12 versions and 12 release processes for no practical benefit,
because the capabilities are almost always used together.
