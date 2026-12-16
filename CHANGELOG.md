# Changelog

All notable changes to django-mcms are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

### Changed

- The 12 `mcms-*` distributions are now one distribution, `django-mcms`, with
  sub-packages `mcms.core`, `mcms.content`, … `mcms.editor` (ADR-016). Import paths
  change from `mcms_<name>` to `mcms.<name>`; Django app labels are unchanged.
- Bundled plugins moved to `mcms/plugins/bundled/`.
- Tests moved to `tests/<sub-package>/` and run without the demo application.
- The demo application moved to `mcms-demo/` and uses SQLite by default.

### Added

- `scripts/check.py` runs lint, format, type and test checks and writes one report.
- `scripts/new_subpackage.py` creates a new sub-package skeleton.
- GitHub Actions for CI (SQLite and Postgres) and for releases to PyPI.
- `DEVELOPMENT.md` with the milestone tracker, conventions and release steps.

### Fixed

- Circular imports in `mcms.design` and `mcms.data` after import sorting. Modules
  inside `mcms` now import names from their defining modules; a test enforces this.
- `RenderTreeSerializer` replaced validation errors with a bare `Exception`, hiding
  which field was wrong. It now raises `InvalidRenderTreeDataError` with the reason.

### Removed

- `docs/Roadmap.md` (replaced by the tracker in `DEVELOPMENT.md`),
  `docs/Package-Publishing.md` (replaced by "Releasing" in `DEVELOPMENT.md`),
  `scripts/create-package.bat`, the root `main.py` and `test.css`.
